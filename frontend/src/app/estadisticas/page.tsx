/**
 * Estadísticas de frecuencia en Next.js ([001] US6; [003] HU-07, FR-041, R-27, pantalla 2): el mismo
 * contenido que `templates/estadisticas/index.html`, con `GET /api/v1/estadisticas/` y los atajos de
 * `GET /api/v1/periodos/atajos/?formulario=estadisticas`. Componente de servidor (pantalla pública):
 * el gráfico es SVG del servidor y la tabla se ordena con enlaces (funciona sin scripts).
 *
 * Con un error, Django responde 422 con los errores por campo y la consulta anterior, que se sigue
 * mostrando ([001] AC-6.8).
 *
 * Rediseño (prototipo/interface-design, 08/12/2026): el gráfico y el número consultado mandan; los
 * controles acompañan. Estilos en ui/estadisticas.css y ui/papel.css (la raíz toma la paleta con
 * `:has(.pagina-estadisticas)`).
 */
import type { Metadata } from "next";
import { preload } from "react-dom";

import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { Callout } from "@/components/callout";
import { EmptyState } from "@/components/empty-state";
import { FrequencyChart } from "@/components/frequency-chart";
import { dosDigitos, fecha, porcentaje } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { conParametros, encabezados, type Parametros } from "@/lib/tablas";
import { EncabezadoOrdenable } from "@/components/data-table";
import { EvolucionChart } from "@/components/evolucion-chart";

import { FormularioEstadisticas } from "./_componentes/formulario-estadisticas";
import { PremiosPeriodo } from "./_componentes/premios-periodo";

export const metadata: Metadata = { title: msg("rot.est_titulo") };

type Frecuencias = components["schemas"]["FrecuenciasDTO"];
type Problema = {
  detail?: string;
  errores?: { campo: string; mensaje: string }[];
  resultado?: Frecuencias;
};

const CAMPOS = [
  "modalidad",
  "desde",
  "hasta",
  "numero",
  "anterior_modalidad",
  "anterior_desde",
  "anterior_hasta",
  "anterior_numero",
] as const;

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[0] : valor) ?? "";
}

/** `AAAA-MM-DD` → `dd/mm/aaaa`, como los valores que muestra el formulario de Django. */
function dma(iso: string | null | undefined): string {
  return iso ? fecha(iso) : "";
}

/** [003] AC-7.5: orden de la tabla (solo presentación); empates por número ascendente. */
function ordenar(numeros: Frecuencias["numeros"], orden: string) {
  const filas = [...numeros];
  if (orden.replace(/^-/, "") === "frecuencia") {
    filas.sort((a, b) => a.numero - b.numero);
    filas.sort((a, b) =>
      orden.startsWith("-") ? b.frecuencia - a.frecuencia : a.frecuencia - b.frecuencia,
    );
  } else {
    filas.sort((a, b) => (orden.startsWith("-") ? b.numero - a.numero : a.numero - b.numero));
  }
  return filas;
}

function ordenValido(valor: string): string {
  return ["numero", "-numero", "frecuencia", "-frecuencia"].includes(valor) ? valor : "numero";
}

export default async function Estadisticas({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  // Tipografía de las cifras (ui/papel.css), precargada como en templates/estadisticas/index.html.
  preload("/static/fuentes/archivo-latin.woff2", {
    as: "font",
    type: "font/woff2",
    crossOrigin: "anonymous",
  });
  const sp = await searchParams;
  const api = await apiServidor();
  const atajos = await api.GET("/api/v1/periodos/atajos/", {
    params: { query: { formulario: "estadisticas" } },
  });
  const listaAtajos = atajos.data ?? [];

  // [003] AC-4.4: `?atajo=<clave>` (sin scripts) precarga el período y lo consulta.
  const consulta: Record<string, string> = Object.fromEntries(CAMPOS.map((c) => [c, uno(sp[c])]));
  const atajo = listaAtajos.find((a) => a.clave === uno(sp.atajo));
  if (atajo && !consulta.desde && !consulta.hasta) {
    consulta.desde = fecha(atajo.desde);
    consulta.hasta = fecha(atajo.hasta);
  }

  const { data, error } = await api.GET("/api/v1/estadisticas/", { params: { query: consulta } });
  const problema = (error ?? {}) as Problema;
  const resultado = data ?? problema.resultado;
  if (!resultado) throw new Error("La API de estadísticas no respondió");
  const errores = Object.fromEntries((problema.errores ?? []).map((e) => [e.campo, e.mensaje]));

  const c = resultado.consulta;
  const valores = {
    desde: dma(c.desde),
    hasta: dma(c.hasta),
    numero: c.numero !== null && c.numero !== undefined ? dosDigitos(c.numero) : "",
  };
  const orden = ordenValido(uno(sp.orden));
  // Rediseño (08/12/2026): la evolución muestra la modalidad consultada o todas (`?evolucion=todas`).
  const evolucion = uno(sp.evolucion) === "todas" ? "todas" : "";
  const ocultos: Record<string, string> = {
    anterior_modalidad: c.modalidad,
    anterior_desde: valores.desde,
    anterior_hasta: valores.hasta,
    anterior_numero: valores.numero,
    orden,
    ...(evolucion ? { evolucion } : {}),
  };
  // Enlaces de orden: la consulta mostrada (válida), nunca la entrada con errores.
  const parametros: Parametros = { modalidad: c.modalidad, ...valores, evolucion };
  const baseEvolucion: Parametros = {
    modalidad: c.modalidad,
    ...valores,
    ...(orden !== "numero" ? { orden } : {}),
  };
  const premios = resultado.premios;
  // 09/12/2026: las barras y los 6 números más frecuentes consultan su número y vuelven a la hoja
  // de frecuencias (como `_href_numero` de Django).
  const baseNumero: Parametros = {
    modalidad: c.modalidad,
    desde: valores.desde,
    hasta: valores.hasta,
    evolucion,
    ...(orden !== "numero" ? { orden } : {}),
  };
  const hrefNumero = (numero: number) =>
    `${conParametros(baseNumero, { numero: dosDigitos(numero) })}#frecuencias`;
  const hrefAtajo = Object.fromEntries(
    listaAtajos.map((a) => [
      a.clave,
      conParametros({ modalidad: c.modalidad }, { atajo: a.clave }),
    ]),
  );
  const hayDatos = resultado.cantidad_sorteos > 0;
  const n = resultado.cantidad_sorteos;
  const consultado = resultado.numero_consultado;

  const columnas = encabezados(
    parametros,
    [
      { id: "numero", texto: msg("rot.numero"), ordenable: true },
      { id: "frecuencia", texto: msg("rot.frecuencia"), ordenable: true, alineacion: "derecha" },
      { id: "porcentaje", texto: msg("rot.porcentaje"), alineacion: "derecha" },
    ],
    orden,
  );

  return (
    <div className="pagina-estadisticas">
      <div className="est-encabezado">
        <h1 className="est-titulo">{msg("rot.est_titulo")}</h1>
        <Callout
          variante="info"
          texto={msg("est.leyenda")}
          id="est-leyenda"
          className="est-leyenda"
        />
      </div>
      {problema.detail && <Callout variante="danger" rol="alert" texto={problema.detail} />}
      {resultado.avisos.map((a) => (
        <Callout key={a} variante="warning" texto={a} />
      ))}

      <FormularioEstadisticas
        modalidades={resultado.modalidades}
        modalidad={c.modalidad}
        desde={valores.desde}
        hasta={valores.hasta}
        numero={errores.numero ? (consulta.numero ?? "") : valores.numero}
        errores={errores}
        atajos={listaAtajos}
        hrefAtajo={hrefAtajo}
        ocultos={ocultos}
        panel={
          premios ? (
            <div className="est-panel-premios">
              <PremiosPeriodo
                premios={premios}
                modalidad={c.modalidad_nombre}
                numeros={resultado.numeros}
                hrefNumero={hrefNumero}
              />
              <EvolucionChart
                series={
                  evolucion
                    ? resultado.evolucion
                    : resultado.evolucion.filter((s) => s.modalidad === c.modalidad)
                }
                modalidad={c.modalidad}
                modalidadNombre={c.modalidad_nombre}
                todas={evolucion === "todas"}
                hrefModalidad={conParametros(baseEvolucion, {})}
                hrefTodas={conParametros(baseEvolucion, { evolucion: "todas" })}
                desde={premios.primera_fecha}
                hasta={premios.ultima_fecha}
              />
            </div>
          ) : (
            hayDatos && (
              <p className="est-nota">
                {msg("est.premios_sin_datos", { modalidad: c.modalidad_nombre })}
              </p>
            )
          )
        }
        cabeza={
          <>
            {hayDatos && (
              <div className="est-hoja__cabeza">
                <h2 id="titulo-resumen" className="est-modalidad">
                  {msg("rot.est_frecuencia_titulo", { modalidad: c.modalidad_nombre })}
                </h2>
                <p className="est-dato">
                  {msgCantidad("rot.est_frecuencia_periodo", n, {
                    desde: dma(resultado.primera_fecha),
                    hasta: dma(resultado.ultima_fecha),
                  })}
                </p>
              </div>
            )}
            {hayDatos && c.modalidad === "PREMIO_EXTRA" && (
              <p className="est-nota est-hoja__nota">{msg("est.premio_extra_numeros")}</p>
            )}
            {resultado.sorteos_sin_informacion > 0 && (
              <Callout
                variante="warning"
                texto={msgCantidad("est.huecos", resultado.sorteos_sin_informacion)}
                className="est-huecos"
              />
            )}
          </>
        }
        resultado={
          hayDatos &&
          consultado && (
            <div className="est-ficha__resultado" id="numero-consultado">
              <p className="est-ficha__frase">
                {msgCantidad("rot.est_numero_consultado", n, {
                  numero: dosDigitos(consultado.numero),
                  frecuencia: consultado.frecuencia,
                  total: n,
                  porcentaje: porcentaje(consultado.porcentaje),
                })}
              </p>
              <p className="est-ficha__cifras" aria-hidden="true">
                <span className="est-bolilla">{dosDigitos(consultado.numero)}</span>
                <span className="est-porcentaje">{porcentaje(consultado.porcentaje)}</span>
              </p>
            </div>
          )
        }
        tabla={
          hayDatos && (
            /* [005] AC-7.4, T125: planilla compacta con la fila del número consultado resaltada. */
            <div className="est-planilla" data-tabla-frecuencias="">
              <table className="est-tabla">
                <caption>{msg("rot.est_caption", { modalidad: c.modalidad_nombre })}</caption>
                <thead>
                  <tr>
                    {columnas.map((e) => (
                      <th
                        key={e.id}
                        scope="col"
                        aria-sort={e.sentido}
                        className={
                          e.alineacion === "derecha"
                            ? "a-la-derecha px-3 py-2 text-right font-medium"
                            : "px-3 py-2 text-left font-medium"
                        }
                      >
                        <EncabezadoOrdenable e={e} />
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {ordenar(resultado.numeros, orden).map((f) => (
                    <tr
                      key={f.numero}
                      id={`frecuencia-${dosDigitos(f.numero)}`}
                      aria-current={f.numero === c.numero ? "true" : undefined}
                    >
                      <th scope="row">{dosDigitos(f.numero)}</th>
                      <td>{f.frecuencia}</td>
                      <td>{porcentaje(f.porcentaje)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )
        }
      >
        {hayDatos ? (
          <FrequencyChart
            numeros={resultado.numeros}
            consultado={c.numero ?? null}
            modalidad={c.modalidad_nombre}
            cantidadSorteos={n}
            hrefNumero={hrefNumero}
          />
        ) : (
          <EmptyState
            icono="chart-column"
            titulo={msg("est.sin_sorteos", { modalidad: c.modalidad_nombre })}
            explicacion={msg("vacio.estadisticas.explicacion")}
          />
        )}
      </FormularioEstadisticas>
    </div>
  );
}
