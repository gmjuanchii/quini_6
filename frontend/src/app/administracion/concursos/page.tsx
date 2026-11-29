/**
 * Administración de sorteos en Next.js ([001] US2; [003] AC-9.3, AC-9.5, FR-041, pantalla 6; [004]
 * HU-06, HU-07): el mismo listado que `templates/resultados/admin/listado.html`, con
 * `GET /api/v1/admin/sorteos/listado/` (50 por página, filtros en la dirección y columna "Revisión").
 * Con un filtro inválido Django responde 422 por campo: se muestran los errores junto a cada campo y
 * el listado sin filtrar (FR-032).
 */
import type { Metadata } from "next";
import Link from "next/link";

import { llamarApi } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { ActionMenu } from "@/components/action-menu";
import { BotonEnviar } from "@/components/boton-enviar";
import { Callout } from "@/components/callout";
import { EmptyState } from "@/components/empty-state";
import { FiltrosSorteos, type CampoFiltro, type DatosFiltros } from "@/components/filtros-sorteos";
import { InsigniaRevision } from "@/components/insignia-revision";
import { Pagination } from "@/components/pagination";
import { RutaNavegacion } from "@/components/ruta-navegacion";
import { boton } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";
import { conParametros, type Parametros } from "@/lib/tablas";
import { cn } from "@/lib/utils";

import { API, BASE, type BloqueAdmin } from "./_componentes/comunes";
import { prepararLote } from "./acciones-ampliacion";

export const metadata: Metadata = { title: msg("admin.titulo_listado") };

type Listado = components["schemas"]["ListadoSorteosAdminDTO"];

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
};

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[valor.length - 1] : valor) ?? "";
}

async function pedir(parametros: Parametros) {
  const consulta = conParametros(parametros);
  return llamarApi("GET", `${API}/listado/${consulta === "?" ? "" : consulta}`);
}

function Estado({ b }: { b: BloqueAdmin | undefined }) {
  if (!b) return null;
  return <span className={cn("estado", b.estado.clase)}>{b.estado.texto}</span>;
}

export default async function ListadoSorteos({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const sp = await searchParams;
  const pedidos: Parametros = Object.fromEntries(CAMPOS.map((c) => [c, uno(sp[c]).trim()]));
  let { response, datos } = await pedir({ ...pedidos, pagina: uno(sp.pagina) });
  let errores: DatosFiltros["errores"] = {};
  if (response.status === 422) {
    const problema = datos as Problema;
    errores = Object.fromEntries(
      (problema.errores ?? []).map((e) => [e.campo as CampoFiltro, e.mensaje]),
    );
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
  const datosFiltros: DatosFiltros = {
    accion: `${BASE}/`,
    valores: conErrores ? pedidos : parametros,
    errores,
    aplicados: conErrores ? 0 : filtros.aplicados,
    resumen: conErrores ? "" : filtros.resumen_texto,
    anios: opciones.anios,
    estados: opciones.estados,
    revisiones: opciones.revisiones,
  };

  return (
    <>
      <RutaNavegacion
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos") },
        ]}
      />
      <h1>{msg("admin.titulo_listado")}</h1>
      {/* [004] FR-002, AC-3.2: los dos botones con la misma variante; apilados a 360 px. */}
      <div className="my-4 grid grid-cols-1 gap-3 sm:flex sm:flex-wrap" data-acciones-sorteos="">
        <Link
          className={boton({ variante: "principal", className: "w-full sm:w-auto" })}
          href="/administracion/extracciones/"
        >
          {msg("adm.extraer")}
        </Link>
        <Link
          className={boton({ variante: "principal", className: "w-full sm:w-auto" })}
          href="/administracion/cargas/"
        >
          {msg("admin.crear")}
        </Link>
      </div>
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
          texto={msg("lote.en_curso", {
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
          <div className="my-4 flex flex-col gap-3">
            <FiltrosSorteos datos={datosFiltros} />
          </div>
          {pagina.elementos.length > 0 ? (
            <>
              <div className="my-3 flex flex-wrap items-center justify-between gap-3">
                <p className="m-0 font-medium" role="status" data-rango-sorteos="">
                  {msg("listado.rango", {
                    desde: pagina.desde,
                    hasta: pagina.hasta,
                    total: pagina.total,
                  })}
                </p>
                {/* [004] AC-8.1, FR-034: todos los sorteos filtrados, no solo esta página. */}
                <form action={prepararLote}>
                  <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
                  {Object.entries(parametros).map(([nombre, valor]) => (
                    <input key={nombre} type="hidden" name={nombre} value={valor ?? ""} />
                  ))}
                  <BotonEnviar
                    variante="secundario"
                    textoTrabajando={msg("form.trabajando_preparar")}
                  >
                    {msg("lote.publicar_filtrados")}
                  </BotonEnviar>
                </form>
              </div>
              <div className="rounded-card border border-border bg-surface shadow-1 max-md:-mx-4 max-md:overflow-x-clip max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:px-4 max-md:shadow-none">
                <table className="apilable">
                  <caption className="visualmente-oculto">{msg("rot.adm_caption")}</caption>
                  <thead>
                    <tr>
                      <th scope="col" className="px-3 py-2 text-left">
                        {msg("rot.sorteo")}
                      </th>
                      <th scope="col" className="px-3 py-2 text-left">
                        {msg("rot.fecha_del_sorteo")}
                      </th>
                      <th scope="col" className="px-3 py-2 text-left">
                        {msg("rot.estado")}
                      </th>
                      <th scope="col" className="px-3 py-2 text-left">
                        {msg("listado.col_revision")}
                      </th>
                      <th scope="col" className="px-3 py-2 text-left">
                        {msg("rot.modalidad")}
                      </th>
                      <th scope="col" className="px-3 py-2">
                        <span className="visualmente-oculto">{msg("listado.col_acciones")}</span>
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {pagina.elementos.map((s) => {
                      const href = `${BASE}/${s.numero}/?${new URLSearchParams({ volver }).toString()}`;
                      return (
                        <tr key={s.numero} className="fila-enlace" data-sorteo={s.numero}>
                          <td
                            data-rotulo={msg("rot.sorteo")}
                            className="cifras align-top whitespace-nowrap"
                          >
                            <Link
                              href={href}
                              data-enlace-fila=""
                              className="font-semibold text-primary"
                            >
                              {msg("rot.numero_sorteo", { numero: s.numero })}
                            </Link>
                          </td>
                          <td
                            data-rotulo={msg("rot.fecha_del_sorteo")}
                            className="cifras align-top whitespace-nowrap"
                          >
                            {fecha(s.fecha)}
                          </td>
                          <td data-rotulo={msg("rot.estado")} className="align-top">
                            <strong>{s.completitud.texto}</strong>
                          </td>
                          <td data-rotulo={msg("listado.col_revision")} className="align-top">
                            <InsigniaRevision revision={s.revision} />
                          </td>
                          <td data-rotulo={msg("rot.modalidad")} className="align-top">
                            <ul className="m-0 flex list-none flex-col gap-1 p-0">
                              {s.filas.map((f) => (
                                <li key={f.modalidad.slug}>
                                  <span className="font-medium">{f.modalidad.nombre}</span>:{" "}
                                  {f.modalidad.tiene_extraccion_propia ? (
                                    <>
                                      {msg("rot.numeros")} <Estado b={f.bloques[0]} /> ·{" "}
                                      {msg("rot.premios")} <Estado b={f.bloques[1]} />
                                    </>
                                  ) : (
                                    <>
                                      {msg("rot.premios")} <Estado b={f.bloques[0]} />
                                    </>
                                  )}
                                </li>
                              ))}
                            </ul>
                          </td>
                          <td className="text-right align-top">
                            <ActionMenu
                              nombre={`${msg("listado.col_acciones")}: ${msg("rot.numero_sorteo", { numero: s.numero })}`}
                              opciones={[
                                { texto: msg("listado.ver"), href, icono: "eye" },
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
                  numeros
                />
              </div>
            </>
          ) : (
            <EmptyState
              variante="sin_resultados"
              titulo={msg("listado.sin_coincidencias")}
              limpiarHref={`${BASE}/`}
              limpiarTexto={msg("listado.quitar")}
            />
          )}
        </>
      )}
    </>
  );
}
