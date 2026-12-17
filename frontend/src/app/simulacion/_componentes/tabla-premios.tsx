/**
 * "Premios" de la simulación ([006] HU-01, T024; ui/patrones.md § 5.6 y § 4.4): sección con
 * `id="premios"` y, con renglones, el `DataTable` de seis columnas (el sorteo enlaza a su detalle
 * público); sin renglones, el `EmptyState` `sin_resultados` (`h3`, `circle-dashed`, sin acción) con
 * el texto que elige la página. Componente de servidor con el mismo marcado que
 * `templates/simulaciones/index.html`. [006] T048 (US5): `BarraResultados` ("Premios 1 a 20 de 47",
 * sin filtros) antes de la tabla y la `Pagination` común después, con enlaces `<a>` que conservan la
 * consulta (`parametros`) y llevan a `#premios` (AC-5.1, AC-5.5, R-08).
 */
import Link from "next/link";

import type { components } from "@/api/esquema";
import { DataTable, type Fila } from "@/components/data-table";
import { BarraResultados } from "@/components/barra-resultados";
import { EmptyState } from "@/components/empty-state";
import { Pagination } from "@/components/pagination";
import { Insignia, insigniaDeClase } from "@/components/status-badge";
import { cantidad, fecha, pesos } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { conParametros, type Encabezado, type Parametros } from "@/lib/tablas";

type Premio = components["schemas"]["PremioSimulado"];
type Resumen = components["schemas"]["ResumenSimulacion"];
/** La página pedida de `GET /api/v1/simulacion/` (`premios`), sin sus renglones. */
export type PaginaPremios = Omit<components["schemas"]["PaginaPremiosSimulados"], "elementos">;

/**
 * Texto del estado vacío: la misma elección que `simulaciones/views.py` (AC-1.5, AC-1.9). La
 * cantidad lleva separador de miles, como "Sorteos considerados"; "" si hay premios.
 */
export function mensajeVacio(resumen: Resumen): string {
  const n = resumen.sorteos_considerados;
  if (n === 0) return msg("sim.sin_informacion");
  return resumen.total_premios === 0 ? msgCantidad("sim.sin_premios", n, { n: cantidad(n) }) : "";
}

function encabezados(): Encabezado[] {
  return [
    { id: "sorteo", texto: msg("sim.col_sorteo"), tipo: "numero" },
    { id: "fecha", texto: msg("sim.col_fecha"), tipo: "fecha" },
    { id: "modalidad", texto: msg("sim.col_modalidad"), tipo: "texto" },
    { id: "aciertos", texto: msg("sim.col_aciertos"), tipo: "cifra" },
    { id: "categoria", texto: msg("sim.col_categoria"), tipo: "texto" },
    { id: "importe", texto: msg("sim.col_importe"), tipo: "cifra" },
  ];
}

/**
 * `?volver=` del enlace al sorteo (16/12/2026, como `volver_detalle` de `simulaciones/views.py`):
 * esta consulta y su página (sin `pagina` en la primera), para que el detalle muestre la
 * combinación y vuelva aquí (`volverASimulacion`).
 */
export function volverDetalle(parametros: Parametros, pagina: number): string {
  const ruta = `/simulacion/${conParametros(parametros, { pagina: pagina > 1 ? pagina : null })}`;
  return new URLSearchParams({ volver: ruta }).toString();
}

function fila(p: Premio, volver: string): Fila {
  return {
    clave: `${p.concurso}-${p.modalidad}-${p.categoria}`,
    celdas: {
      sorteo: (
        <Link href={`/resultados/${p.concurso}/?${volver}`}>
          {msg("rot.numero_sorteo", { numero: p.concurso })}
        </Link>
      ),
      fecha: fecha(p.fecha),
      modalidad: p.modalidad_nombre,
      // ui/simulacion.css: los aciertos también como 6 casilleros, k pintados (decorativos).
      aciertos: (
        <span className="sim-aciertos">
          <span className="sim-aciertos__tira" aria-hidden="true">
            {[1, 2, 3, 4, 5, 6].map((k) => (
              <span key={k} data-acierto={k <= p.aciertos ? "" : undefined} />
            ))}
          </span>
          <span>{msgCantidad("rot.n_aciertos", p.aciertos)}</span>
        </span>
      ),
      // [006] T033, AC-2.7: debajo de la categoría, la insignia del estado "En revisión" (§ 4.5).
      categoria: p.en_revision ? (
        <span className="flex flex-col gap-1 max-md:items-end">
          <span>{p.categoria}</span>{" "}
          <span>
            <Insignia {...insigniaDeClase(msg("rot.en_revision"), "estado--warning")} />
          </span>
        </span>
      ) : (
        p.categoria
      ),
      // ui/patrones.md § 5.6: el texto de pendiente va en texto común, sin alinear como cifra.
      importe: p.importe_pendiente ? (
        <span className="block text-left whitespace-normal" data-importe-pendiente="">
          {msg("rot.premios_pendientes")}
        </span>
      ) : (
        pesos(p.importe)
      ),
    },
  };
}

export function TablaPremios({
  premios,
  pagina,
  parametros,
  mensajeVacio,
}: {
  premios: Premio[];
  /** Total, rango y páginas de la respuesta (`premios` de la API). */
  pagina: PaginaPremios;
  /** La consulta normalizada que conservan los enlaces de página (`parametrosDeConsulta`). */
  parametros: Parametros;
  /** `sim.sin_premios` / `sim.sin_informacion` ya resuelto; se usa si no hay renglones. */
  mensajeVacio: string;
}) {
  return (
    <section
      className="seccion-detalle sim-hoja sim-premios"
      aria-labelledby="premios"
      data-seccion=""
    >
      <h2 id="premios" tabIndex={-1} className="sim-rotulo scroll-mt-4">
        {msg("sim.titulo_premios")}
      </h2>
      {premios.length > 0 ? (
        <>
          <BarraResultados
            rango={msgCantidad("sim.barra_premios", pagina.total, {
              desde: pagina.desde,
              hasta: pagina.hasta,
              total: pagina.total,
            })}
          />
          <DataTable
            titulo={msg("sim.titulo_premios")}
            encabezados={encabezados()}
            filas={premios.map((p) => fila(p, volverDetalle(parametros, pagina.pagina)))}
            clasesCelda={{ sorteo: "font-semibold" }}
            sinTraducir={["modalidad"]}
            className="premios-simulados sim-planilla"
          />
          <Pagination
            pagina={pagina.pagina}
            paginas={pagina.paginas}
            parametros={parametros}
            ancla="premios"
          />
        </>
      ) : (
        <EmptyState
          variante="sin_resultados"
          icono="circle-dashed"
          nivel={3}
          titulo={mensajeVacio}
        />
      )}
    </section>
  );
}
