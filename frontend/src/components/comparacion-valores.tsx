/**
 * ComparacionValores ([004] FR-019, AC-2.3, R-11, contracts/componentes.md § 1): componente de
 * servidor con el mismo marcado que `templates/ui/_comparacion_valores.html`. Tabla "Dato · Publicado
 * vigente · Nuevo" con `<caption>`; las filas que cambian llevan fondo destacado y la insignia de
 * texto "Cambia" (nunca solo color). Los textos ya vienen formateados por Django.
 */
import type { components } from "@/api/esquema";
import { insignia } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";

export type ComparacionDato = components["schemas"]["ComparacionDatoDTO"];

export function ComparacionValores({ filas }: { filas: ComparacionDato[] }) {
  return (
    <table className="apilable comparacion-valores my-3">
      <caption className="px-3 py-2 text-left font-semibold">
        {msg("carga.origen_publicado")} · {msg("carga.origen_nuevo")}
      </caption>
      <thead>
        <tr>
          <th scope="col" className="px-3 py-2 text-left">
            {msg("rot.dato")}
          </th>
          <th scope="col" className="px-3 py-2 text-left">
            {msg("carga.origen_publicado")}
          </th>
          <th scope="col" className="px-3 py-2 text-left">
            {msg("carga.origen_nuevo")}
          </th>
        </tr>
      </thead>
      <tbody>
        {filas.map((f) => (
          <tr
            key={f.clave}
            data-comparacion={f.clave}
            data-cambia={f.cambia ? "" : undefined}
            className={f.cambia ? "bg-warning-soft" : undefined}
          >
            <th scope="row" className="px-3 py-2 text-left font-medium">
              {f.rotulo}
              {f.cambia && (
                <span className={insignia({ variante: "warning", className: "ml-2" })}>
                  {msg("carga.origen_cambia")}
                </span>
              )}
            </th>
            <td data-rotulo={msg("carga.origen_publicado")} className="cifras px-3 py-2">
              {f.publicado}
            </td>
            <td data-rotulo={msg("carga.origen_nuevo")} className="cifras px-3 py-2">
              {f.nuevo}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
