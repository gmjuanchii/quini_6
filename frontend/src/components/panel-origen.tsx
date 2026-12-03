/**
 * PanelOrigen ([004] FR-018, AC-2.2, AC-5.3, contracts/componentes.md § 1): componente de servidor
 * con el mismo marcado que `templates/ui/_panel_origen.html`. `<details>` "Origen" (abierto en la
 * página de publicación) con el archivo y su descarga (la atiende Django), la versión del contrato,
 * cuándo y quién cargó, la fuente registrada, el estado del sorteo en el archivo y una tabla por
 * dato con procedencia, discrepancias, observaciones y marcas como texto.
 */
import type { components } from "@/api/esquema";
import { insignia } from "@/components/ui/variantes";
import { fechaHora } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

export type OrigenBloque = components["schemas"]["OrigenBloqueDTO"];

function Item({ rotulo, children }: { rotulo: string; children: React.ReactNode }) {
  return (
    <div>
      <dt className="text-sm text-muted-foreground">{rotulo}</dt>
      <dd className="contenido-usuario m-0">{children}</dd>
    </div>
  );
}

export function PanelOrigen({
  origen,
  abierto = false,
}: {
  origen: OrigenBloque;
  abierto?: boolean;
}) {
  const sorteo = origen.sorteo;
  return (
    <details
      className="panel-origen my-3 rounded-card border border-border bg-surface p-3"
      data-panel-origen=""
      open={abierto}
    >
      <summary className="cursor-pointer font-semibold">{msg("carga.origen")}</summary>
      <dl className="mt-3 grid gap-x-4 gap-y-2 sm:grid-cols-2">
        <Item rotulo={msg("carga.origen_archivo")}>
          {origen.archivo}
          {origen.descarga && (
            <>
              {" · "}
              <a href={origen.descarga} className="text-primary" download>
                {msg("carga.descargar", { nombre: origen.archivo })}
              </a>
            </>
          )}
        </Item>
        <Item rotulo={msg("carga.origen_version")}>{origen.version_contrato}</Item>
        <Item rotulo={msg("carga.origen_cargado_el")}>{fechaHora(origen.cargado_en)}</Item>
        <Item rotulo={msg("carga.origen_cargado_por")}>{origen.cargado_por}</Item>
        <Item rotulo={msg("carga.origen_fuente")}>{origen.fuente_texto || "—"}</Item>
        <Item rotulo={msg("rot.res_estado_sorteo")}>
          {sorteo.estado_texto || "—"}
          {sorteo.motivos.length > 0 && ` — ${sorteo.motivos.join(" | ")}`}
          {sorteo.sin_corroborar && ` · ${msg("carga.marca_sin_corroborar")}`}
        </Item>
      </dl>
      {origen.datos.length > 0 && (
        <table className="apilable mt-3">
          <caption className="visualmente-oculto">
            {msg("carga.origen")}: {origen.archivo}
          </caption>
          <thead>
            <tr>
              <th scope="col" className="px-3 py-2 text-left">
                {msg("rot.dato")}
              </th>
              <th scope="col" className="px-3 py-2 text-left">
                {msg("carga.origen_procedencia")}
              </th>
              <th scope="col" className="px-3 py-2 text-left">
                {msg("carga.origen_discrepancias")}
              </th>
              <th scope="col" className="px-3 py-2 text-left">
                {msg("carga.origen_observaciones")}
              </th>
            </tr>
          </thead>
          <tbody>
            {origen.datos.map((d) => (
              <tr key={d.clave} data-dato-origen={d.clave}>
                <th scope="row" className="px-3 py-2 text-left align-top font-medium">
                  {d.rotulo}
                  {d.marcas.map((m) => (
                    <span key={m} className={insignia({ variante: "info", className: "ml-2" })}>
                      {m}
                    </span>
                  ))}
                </th>
                <td
                  data-rotulo={msg("carga.origen_procedencia")}
                  className="px-3 py-2 align-top break-words"
                >
                  {d.procedencia.length > 0
                    ? d.procedencia.map((p) => (
                        <p key={p} className="m-0">
                          {p}
                        </p>
                      ))
                    : "—"}
                </td>
                <td
                  data-rotulo={msg("carga.origen_discrepancias")}
                  className="px-3 py-2 align-top break-words"
                >
                  {d.discrepancia ?? "—"}
                </td>
                <td
                  data-rotulo={msg("carga.origen_observaciones")}
                  className="px-3 py-2 align-top break-words"
                >
                  {d.observaciones.length > 0
                    ? d.observaciones.map((o) => (
                        <p key={o} className="m-0">
                          {o}
                        </p>
                      ))
                    : "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </details>
  );
}
