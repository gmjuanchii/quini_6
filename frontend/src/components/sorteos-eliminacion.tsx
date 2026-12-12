/**
 * [004] HU-10, AC-10.3, AC-10.6: conteos y los sorteos de la eliminación, paginados de a 50, con lo
 * que pasa con cada uno. Terminada, solo quedan los que quedaron fuera (RN-25). Mismo marcado que
 * `templates/resultados/admin/_sorteos_eliminacion.html`.
 */
import Link from "next/link";

import type { components } from "@/api/esquema";
import { Pagination } from "@/components/pagination";
import { columna } from "@/components/ui/variantes";
import { fecha } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

export type EliminacionLote = components["schemas"]["EliminacionLoteDTO"];

export function SorteosEliminacion({ lote }: { lote: EliminacionLote }) {
  const { conteos, sorteos } = lote;
  return (
    <section className="flex flex-col gap-4" data-resumen-eliminacion="">
      {lote.estado !== "TERMINADA" ? (
        <dl className="m-0 grid grid-cols-1 gap-x-6 gap-y-2 sm:grid-cols-2">
          <div className="flex justify-between gap-3">
            <dt>{msg("elim_lote.conteo_eliminar")}</dt>
            <dd className="cifras m-0 font-semibold">{conteos.eliminar}</dd>
          </div>
          <div className="flex justify-between gap-3">
            <dt>{msg("elim_lote.conteo_fuera")}</dt>
            <dd className="cifras m-0 font-semibold">{conteos.fuera}</dd>
          </div>
        </dl>
      ) : (
        sorteos.elementos.length > 0 && <h2 className="m-0">{msg("elim_lote.quedaron_fuera")}</h2>
      )}
      {sorteos.elementos.length > 0 && (
        <>
          <div className="rounded-card border border-border bg-surface max-md:-mx-4 max-md:overflow-x-clip max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:px-4 max-md:shadow-none">
            <table className="apilable">
              <caption className="visualmente-oculto">{msg("elim_lote.caption")}</caption>
              <thead>
                <tr>
                  <th scope="col" className={columna({ tipo: "numero" })}>
                    {msg("rot.sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "fecha" })}>
                    {msg("rot.fecha_del_sorteo")}
                  </th>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("elim_lote.col_resultado")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {sorteos.elementos.map((s) => (
                  <tr
                    key={s.numero}
                    data-sorteo={s.numero}
                    data-se-elimina={s.se_elimina ? "" : undefined}
                  >
                    <td
                      data-tipo="numero"
                      data-rotulo={msg("rot.sorteo")}
                      className={columna({
                        tipo: "numero",
                        className: "align-top whitespace-nowrap",
                      })}
                    >
                      <Link
                        href={`/administracion/concursos/${s.numero}/`}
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
                      data-tipo="texto"
                      data-rotulo={msg("elim_lote.col_resultado")}
                      className={columna({ tipo: "texto", className: "align-top" })}
                    >
                      {s.se_elimina
                        ? msg("elim_lote.se_elimina_fila")
                        : msg("elim_lote.queda_fuera", { motivo: s.motivo })}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination pagina={sorteos.pagina} paginas={sorteos.paginas} parametros={{}} />
        </>
      )}
    </section>
  );
}
