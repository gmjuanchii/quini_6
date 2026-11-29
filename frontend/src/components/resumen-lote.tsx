/**
 * ResumenLote ([004] AC-8.2, AC-8.3, AC-8.5, AC-8.8, contracts/componentes.md § 4.1): mismo marcado
 * que `templates/ui/_resumen_lote.html`. Conteos (con la tabla por modalidad del hallazgo U2), "Quedan
 * fuera" agrupado por sorteo, "Advertencias" y, terminada, "Publicados" y "Quedaron fuera".
 */
import type { components } from "@/api/esquema";
import { msg } from "@/lib/mensajes";

export type PublicacionLote = components["schemas"]["PublicacionLoteDTO"];

export function ResumenLote({ lote }: { lote: PublicacionLote }) {
  const { conteos } = lote;
  const terminada = lote.estado === "TERMINADA";
  const filas: [Parameters<typeof msg>[0], number][] = [
    ["lote.conteo_sorteos", conteos.sorteos],
    ["lote.conteo_bloques", conteos.bloques],
    ["lote.conteo_correcciones", conteos.correcciones],
    ["lote.conteo_advertencias", conteos.con_advertencias],
    ["lote.conteo_fuera", conteos.fuera],
  ];
  return (
    <section className="flex flex-col gap-4" data-resumen-lote="">
      {!terminada ? (
        <>
          <dl className="m-0 grid grid-cols-1 gap-x-6 gap-y-2 sm:grid-cols-2">
            {filas.map(([clave, valor]) => (
              <div key={clave} className="flex justify-between gap-3">
                <dt>{msg(clave)}</dt>
                <dd className="cifras m-0 font-semibold">{valor}</dd>
              </div>
            ))}
          </dl>
          {conteos.por_modalidad.length > 0 && (
            <table className="apilable" data-por-modalidad="">
              <caption className="text-left font-semibold">{msg("lote.por_modalidad")}</caption>
              <thead>
                <tr>
                  <th scope="col" className="px-3 py-2 text-left">
                    {msg("lote.col_modalidad")}
                  </th>
                  <th scope="col" className="px-3 py-2 text-right">
                    {msg("lote.col_numeros")}
                  </th>
                  <th scope="col" className="px-3 py-2 text-right">
                    {msg("lote.col_premios")}
                  </th>
                </tr>
              </thead>
              <tbody>
                {conteos.por_modalidad.map((m) => (
                  <tr key={m.modalidad}>
                    <th
                      scope="row"
                      data-rotulo={msg("lote.col_modalidad")}
                      className="px-3 py-2 text-left font-medium"
                    >
                      {m.modalidad_texto}
                    </th>
                    <td
                      data-rotulo={msg("lote.col_numeros")}
                      className="cifras px-3 py-2 text-right"
                    >
                      {m.numeros}
                    </td>
                    <td
                      data-rotulo={msg("lote.col_premios")}
                      className="cifras px-3 py-2 text-right"
                    >
                      {m.premios}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      ) : (
        <>
          <h2 className="m-0 text-xl font-semibold">{msg("lote.publicados")}</h2>
          {lote.publicados.length > 0 ? (
            <ul className="m-0 flex flex-col gap-1 pl-5">
              {lote.publicados.map((g) => (
                <li key={g.numero}>
                  {msg("rot.sorteo_numero", { numero: g.numero })}:{" "}
                  {g.bloques
                    .map((b) => `${b.modalidad_texto} (${b.bloque_texto.toLowerCase()})`)
                    .join(" · ")}
                </li>
              ))}
            </ul>
          ) : (
            <p className="m-0">—</p>
          )}
        </>
      )}

      {lote.fuera.elementos.length > 0 && (
        <>
          <h2 className="m-0 text-xl font-semibold">
            {msg(terminada ? "lote.quedaron_fuera" : "lote.fuera")}
          </h2>
          {lote.fuera.elementos.map((g) => (
            <div key={g.numero} className="flex flex-col gap-1">
              <h3 className="m-0 text-base font-semibold">
                {msg("rot.sorteo_numero", { numero: g.numero })}
              </h3>
              <ul className="m-0 flex flex-col gap-1 pl-5">
                {g.bloques.map((b, i) => (
                  <li key={i}>
                    <span className="font-medium">
                      {b.modalidad_texto} · {b.bloque_texto}
                    </span>
                    {b.motivos.map((m) => `: ${m}`).join("")}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </>
      )}

      {lote.estado === "PREPARADA" && lote.advertencias.length > 0 && (
        <>
          <h2 className="m-0 text-xl font-semibold">{msg("lote.advertencias")}</h2>
          {lote.advertencias.map((a, i) => (
            <div key={i} className="flex flex-col gap-1">
              <h3 className="m-0 text-base font-semibold">
                {msg("rot.sorteo_numero", { numero: a.numero })} · {a.modalidad_texto} ·{" "}
                {a.bloque_texto}
              </h3>
              <ul className="m-0 flex flex-col gap-1 pl-5">
                {a.textos.map((t, j) => (
                  <li key={j}>{t}</li>
                ))}
              </ul>
            </div>
          ))}
        </>
      )}
    </section>
  );
}
