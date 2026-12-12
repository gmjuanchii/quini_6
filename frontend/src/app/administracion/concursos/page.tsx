/**
 * Administración de sorteos en Next.js ([001] US2; [003] AC-9.3, AC-9.5, FR-041, pantalla 6; [004]
 * HU-06, HU-07): el mismo listado que `templates/resultados/admin/listado.html`, con
 * `GET /api/v1/admin/sorteos/listado/` (50 por página, filtros en la dirección y columna "Revisión").
 * Con un filtro inválido Django responde 422 por campo: se muestran los errores junto a cada campo y
 * el listado sin filtrar (FR-032). [005] HU-05, T096 (ui/patrones.md § 3.1): PageHeader con "Extraer
 * sorteo" y "Cargar sorteo" secundarios, Filtros en tres grupos, BarraResultados (filtros aplicados de
 * `aplicados_lista`), tipos de columna y el resumen de "Modalidad" de la API, en una línea. [004]
 * HU-10: la casilla de cada sorteo, "Eliminar los seleccionados" y "Eliminar los ‹n› sorteos
 * filtrados".
 */
import type { Metadata } from "next";
import Link from "next/link";

import { llamarApi } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { ActionMenu } from "@/components/action-menu";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { EmptyState } from "@/components/empty-state";
import { BarraResultados } from "@/components/barra-resultados";
import { Filtros, type DatosFiltrosGenericos } from "@/components/filtros";
import { PageHeader } from "@/components/page-header";
import { Pagination } from "@/components/pagination";
import { insigniaCompletitud } from "@/app/resultados/_componentes/resultados";
import { Insignia, InsigniaRevision } from "@/components/status-badge";
import { boton, columna } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fecha } from "@/lib/formato";
import { type ClaveMensaje, msg, msgCantidad } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { conParametros, type Parametros } from "@/lib/tablas";
import { cn } from "@/lib/utils";

import { API, BASE } from "./_componentes/comunes";
import { prepararEliminacion, prepararLote } from "./acciones-ampliacion";

export const metadata: Metadata = { title: msg("admin.titulo_listado") };

/** [004] D-24: "Quitar filtros" muestra todos los sorteos; sin `estado` vuelve "No publicados". */
const SIN_FILTROS = `${BASE}/?estado=todos`;

type Listado = components["schemas"]["ListadoSorteosAdminDTO"];

type CampoFiltro =
  "anio" | "numero_desde" | "numero_hasta" | "fecha_desde" | "fecha_hasta" | "estado" | "revision";
type FiltroAplicadoApi = components["schemas"]["FiltroAplicadoDTO"];

const CAMPOS: CampoFiltro[] = [
  "anio",
  "numero_desde",
  "numero_hasta",
  "fecha_desde",
  "fecha_hasta",
  "estado",
  "revision",
];

type Problema = {
  errores?: { campo: string; mensaje: string }[];
  opciones?: Listado["opciones"];
  aplicados_lista?: FiltroAplicadoApi[];
};

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[valor.length - 1] : valor) ?? "";
}

async function pedir(parametros: Parametros) {
  const consulta = conParametros(parametros);
  return llamarApi("GET", `${API}/listado/${consulta === "?" ? "" : consulta}`);
}

/** [005] AC-5.5: el resumen en una línea; cada "·" aparte y oculto al lector; color por tono. */
function ResumenModalidades({ texto, tono }: { texto: string; tono: "neutral" | "warning" }) {
  return (
    <span
      className={cn("text-sm", tono === "warning" ? "text-warning-text" : "text-muted-foreground")}
      data-resumen-modalidades=""
      data-tono={tono}
    >
      {texto.split(" · ").map((parte, i) => (
        <span key={parte}>
          {i > 0 ? (
            <>
              {" "}
              <span aria-hidden="true">·</span>{" "}
            </>
          ) : null}
          <span>{parte}</span>
        </span>
      ))}
    </span>
  );
}

const ACCIONES = (
  <>
    <Link
      href="/administracion/extracciones/"
      data-variante="secundario"
      className={boton({ variante: "secundario", className: "w-full md:w-auto" })}
    >
      <span>{msg("adm.extraer")}</span>
    </Link>
    <Link
      href="/administracion/cargas/"
      data-variante="secundario"
      className={boton({ variante: "secundario", className: "w-full md:w-auto" })}
    >
      <span>{msg("admin.crear")}</span>
    </Link>
  </>
);

export default async function ListadoSorteos({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const pedidos: Parametros = Object.fromEntries(CAMPOS.map((c) => [c, uno(sp[c]).trim()]));
  let { response, datos } = await pedir({ ...pedidos, pagina: uno(sp.pagina) });
  let errores: Partial<Record<CampoFiltro, string>> = {};
  let aplicadosValidos: FiltroAplicadoApi[] | null = null;
  if (response.status === 422) {
    const problema = datos as Problema;
    errores = Object.fromEntries(
      (problema.errores ?? []).map((e) => [e.campo as CampoFiltro, e.mensaje]),
    );
    aplicadosValidos = problema.aplicados_lista ?? [];
    ({ response, datos } = await pedir({}));
  }
  await verificarRespuesta(response);
  if (!response.ok) throw new Error(`La API de administración respondió ${response.status}`);
  const listado = datos as Listado;
  const { filtros, opciones, pagina } = listado;
  const conErrores = Object.keys(errores).length > 0;

  // Los parámetros vigentes (los que Django aplicó, normalizados) se conservan en las páginas.
  const parametros: Parametros = conErrores
    ? {}
    : Object.fromEntries(
        CAMPOS.map((c) => [c, filtros[c] == null ? "" : String(filtros[c])]).filter(([, v]) => v),
      );
  const volver = `${BASE}/${conParametros({ ...parametros, pagina: String(pagina.pagina) })}`;
  const valores = conErrores ? pedidos : parametros;
  const campo = (
    nombre: CampoFiltro,
    clave: ClaveMensaje,
    tipo: "select" | "numero" | "fecha",
    lista?: { valor: string; texto: string }[],
    todos?: string,
  ) => ({
    nombre,
    etiqueta: msg(clave),
    tipo,
    valor: valores[nombre] ?? "",
    error: errores[nombre],
    opciones: lista,
    todos,
  });
  // [005] RN-03, R-06: los mismos tres grupos que `_formulario_filtros` de Django.
  const datosFiltros: DatosFiltrosGenericos = {
    accion: `${BASE}/`,
    aplicados: conErrores ? 0 : filtros.aplicados,
    abierto: conErrores,
    grupos: [
      {
        leyenda: msg("filtros.grupo_sorteo"),
        campos: [
          campo(
            "anio",
            "listado.anio",
            "select",
            opciones.anios.map((a) => ({ valor: String(a), texto: String(a) })),
          ),
          campo("numero_desde", "listado.numero_desde", "numero"),
          campo("numero_hasta", "listado.numero_hasta", "numero"),
        ],
      },
      {
        leyenda: msg("filtros.grupo_fecha"),
        campos: [
          campo("fecha_desde", "listado.fecha_desde", "fecha"),
          campo("fecha_hasta", "listado.fecha_hasta", "fecha"),
        ],
      },
      {
        leyenda: msg("filtros.grupo_situacion"),
        campos: [
          // [004] D-24: la opción vacía es el valor por defecto, "No publicados".
          campo(
            "estado",
            "listado.estado",
            "select",
            opciones.estados,
            msg("listado.no_publicados"),
          ),
          campo("revision", "listado.revision", "select", opciones.revisiones),
        ],
      },
    ],
  };
  // [005] RN-04, AC-5.3: cada filtro aplicado se quita con un enlace al mismo listado.
  const aplicados = (aplicadosValidos ?? filtros.aplicados_lista ?? []).map((f) => ({
    texto: f.texto,
    quitar: `${BASE}/${f.quitar}`,
  }));
  const rango = msgCantidad("listado.rango", pagina.total, {
    desde: pagina.desde,
    hasta: pagina.hasta,
    total: pagina.total,
  });

  return (
    <>
      {/* [005] AC-5.1, [004] AC-3.2: "Extraer sorteo" y "Cargar sorteo" secundarios e iguales
          (la pantalla no tiene principal, RN-01). */}
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos") },
        ]}
        acciones={ACCIONES}
      />
      {listado.lote_terminado && (
        // [004] AC-8.10 (U1): una sola vez, a quien inició el lote, enlazado a su resumen.
        <Callout variante="success" rol="status" className="my-3">
          <Link
            href={listado.lote_terminado.href}
            className="font-medium text-foreground underline"
          >
            {listado.lote_terminado.texto}
          </Link>
        </Callout>
      )}
      {listado.lote_en_curso && (
        // [004] AC-8.10: publicación en curso, para cualquier administrador, con su avance.
        <Callout
          variante="info"
          rol="status"
          className="my-3"
          texto={msgCantidad("lote.en_curso", listado.lote_en_curso.avance.total, {
            correo: listado.lote_en_curso.creada_por,
            procesados: listado.lote_en_curso.avance.procesados,
            total: listado.lote_en_curso.avance.total,
          })}
        >
          <p className="m-0 mt-1">
            <Link href={listado.lote_en_curso.href} className="font-medium">
              {msg("lote.ver_avance")}
            </Link>
          </p>
        </Callout>
      )}
      {opciones.anios.length === 0 ? (
        <EmptyState
          icono="list-ordered"
          titulo={msg("admin.sin_concursos")}
          accion={{ texto: msg("vacio.resultados.accion_cargar"), href: `${BASE}/nuevo/` }}
        />
      ) : (
        <>
          <div className="my-4 flex flex-col gap-4">
            <Filtros datos={datosFiltros} />
            {pagina.elementos.length > 0 ? (
              <BarraResultados rango={rango} aplicados={aplicados} quitarTodos={SIN_FILTROS}>
                {/* [004] AC-8.1, FR-034: todos los sorteos filtrados, no solo esta página. */}
                <form action={prepararLote}>
                  <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
                  {Object.entries(parametros).map(([nombre, valor]) => (
                    <input key={nombre} type="hidden" name={nombre} value={valor ?? ""} />
                  ))}
                  <BotonEnviar
                    variante="secundario"
                    textoTrabajando={msg("form.trabajando_preparar")}
                    className="w-full md:w-auto"
                  >
                    {msgCantidad("listado.publicar_n", pagina.total)}
                  </BotonEnviar>
                </form>
                {/* [004] HU-10, D-25: eliminar los sorteos marcados (las casillas de la tabla van con
                    form="eliminar-seleccion") o todos los filtrados; dos pasos (NFR-010). */}
                <form id="eliminar-seleccion" action={prepararEliminacion}>
                  <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
                  <input type="hidden" name="alcance" value="seleccion" />
                  {Object.entries(parametros).map(([nombre, valor]) => (
                    <input key={nombre} type="hidden" name={nombre} value={valor ?? ""} />
                  ))}
                  <BotonEnviar
                    variante="secundario"
                    textoTrabajando={msg("form.trabajando_preparar")}
                    className="w-full md:w-auto"
                  >
                    {msg("listado.eliminar_seleccionados")}
                  </BotonEnviar>
                </form>
                <form action={prepararEliminacion}>
                  <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
                  <input type="hidden" name="alcance" value="filtrados" />
                  {Object.entries(parametros).map(([nombre, valor]) => (
                    <input key={nombre} type="hidden" name={nombre} value={valor ?? ""} />
                  ))}
                  <BotonEnviar
                    variante="secundario"
                    textoTrabajando={msg("form.trabajando_preparar")}
                    className="w-full md:w-auto"
                  >
                    {msgCantidad("listado.eliminar_n", pagina.total)}
                  </BotonEnviar>
                </form>
              </BarraResultados>
            ) : (
              <BarraResultados rango={rango} aplicados={aplicados} quitarTodos={SIN_FILTROS} />
            )}
          </div>
          {pagina.elementos.length > 0 ? (
            <>
              <div className="rounded-card border border-border bg-surface max-md:-mx-4 max-md:overflow-x-clip max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:px-4 max-md:shadow-none">
                <table className="apilable">
                  <caption className="visualmente-oculto">{msg("rot.adm_caption")}</caption>
                  <thead>
                    <tr>
                      <th scope="col" className={columna({ tipo: "numero" })}>
                        {msg("rot.sorteo")}
                      </th>
                      <th scope="col" className={columna({ tipo: "fecha" })}>
                        {msg("rot.fecha_del_sorteo")}
                      </th>
                      <th scope="col" className={columna({ tipo: "estado" })}>
                        {msg("rot.estado")}
                      </th>
                      <th scope="col" className={columna({ tipo: "estado" })}>
                        {msg("listado.col_revision")}
                      </th>
                      <th scope="col" className={columna({ tipo: "texto" })}>
                        {msg("rot.modalidad")}
                      </th>
                      <th scope="col" className={columna({ tipo: "acciones" })}>
                        <span className="visualmente-oculto">{msg("listado.col_acciones")}</span>
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {pagina.elementos.map((s) => {
                      const href = `${BASE}/${s.numero}/?${new URLSearchParams({ volver }).toString()}`;
                      return (
                        <tr key={s.numero} data-sorteo={s.numero}>
                          <td
                            data-tipo="numero"
                            data-rotulo={msg("rot.sorteo")}
                            className={columna({
                              tipo: "numero",
                              className: "align-top whitespace-nowrap",
                            })}
                          >
                            {/* [004] HU-10: la casilla del sorteo, del formulario de arriba. */}
                            <label
                              className="mr-2 inline-flex min-h-6 min-w-6 cursor-pointer items-center justify-center align-middle"
                              data-seleccion-sorteo=""
                            >
                              <input
                                type="checkbox"
                                name="numeros"
                                value={s.numero}
                                form="eliminar-seleccion"
                                className="size-[1.125rem] accent-primary"
                              />
                              <span className="visualmente-oculto">
                                {msg("listado.seleccionar", { numero: s.numero })}
                              </span>
                            </label>{" "}
                            <Link
                              href={href}
                              className="inline-flex min-h-6 items-center font-semibold text-primary"
                            >
                              {msg("rot.numero_sorteo", { numero: s.numero })}
                            </Link>
                          </td>
                          <td
                            data-tipo="fecha"
                            data-rotulo={msg("rot.fecha_del_sorteo")}
                            className={columna({
                              tipo: "fecha",
                              className: "align-top whitespace-nowrap",
                            })}
                          >
                            {fecha(s.fecha)}
                          </td>
                          <td
                            data-tipo="estado"
                            data-rotulo={msg("rot.estado")}
                            className={columna({ tipo: "estado", className: "align-top" })}
                          >
                            {/* [005] AC-6.6, T117: la completitud como insignia (§ 4.5). */}
                            <Insignia {...insigniaCompletitud(s.completitud)} />
                          </td>
                          <td
                            data-tipo="estado"
                            data-rotulo={msg("listado.col_revision")}
                            className={columna({ tipo: "estado", className: "align-top" })}
                          >
                            <InsigniaRevision revision={s.revision} />
                          </td>
                          <td
                            data-tipo="texto"
                            data-rotulo={msg("rot.modalidad")}
                            className={columna({ tipo: "texto", className: "align-top" })}
                          >
                            <ResumenModalidades
                              texto={s.resumen_modalidades.texto}
                              tono={s.resumen_modalidades.tono}
                            />
                          </td>
                          <td
                            data-tipo="acciones"
                            className={columna({ tipo: "acciones", className: "align-top" })}
                          >
                            <ActionMenu
                              nombre={`${msg("listado.col_acciones")}: ${msg("rot.numero_sorteo", { numero: s.numero })}`}
                              opciones={[
                                // [005] AC-5.6: sin "Ver sorteo" (el número es el enlace).
                                {
                                  // [004] AC-9.1
                                  texto: msg("eliminar.accion"),
                                  href: `${BASE}/${s.numero}/eliminar/?${new URLSearchParams({ volver }).toString()}`,
                                  icono: "trash-2",
                                  destructivo: true,
                                },
                              ]}
                            />
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <div className="mt-4">
                <Pagination
                  pagina={pagina.pagina}
                  paginas={pagina.paginas}
                  parametros={parametros}
                />
              </div>
            </>
          ) : (
            <EmptyState
              variante="sin_resultados"
              titulo={msg("listado.sin_coincidencias")}
              limpiarHref={SIN_FILTROS}
              limpiarTexto={msg("listado.quitar")}
            />
          )}
        </>
      )}
    </>
  );
}
