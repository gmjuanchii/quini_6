/**
 * Rejilla de 6 de la simulación ([006] HU-01, T024; ui/patrones.md § 5.6 y § 3.3): `fieldset`
 * "Combinación" con su ayuda y los campos "Número 1"…"Número 6" (`n1`…`n6`), 3 columnas a 360 px y 6
 * desde 768 px. Componentes de servidor con el mismo marcado que `templates/simulaciones/index.html`.
 *
 * [006] T039 (HU-03): con los errores del `422` (`campo`, `mensaje`), cada campo con error lleva
 * `aria-invalid` y `aria-describedby` hacia su línea, y las líneas ("Número 5: El 07 ya está en la
 * combinación", `sim.error_campo`) van debajo de la rejilla, no dentro de cada celda; arriba del
 * formulario, `ResumenErrores` enlaza a cada campo (AC-3.1 a AC-3.7).
 */
import { Callout } from "@/components/callout";
import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";

export type CampoNumero = { nombre: string; valor: string; error?: string };
export type ErrorCampo = { campo: string; mensaje: string };

/** Los campos del formulario, en su orden (el del resumen de errores). */
export const CAMPOS = ["n1", "n2", "n3", "n4", "n5", "n6", "desde", "hasta"] as const;

/** Los seis campos vacíos (`n1`…`n6`), para la página sin consulta. */
export const CAMPOS_VACIOS: CampoNumero[] = [1, 2, 3, 4, 5, 6].map((k) => ({
  nombre: `n${k}`,
  valor: "",
}));

/** Rótulo visible de un campo ("Número 3", "Fecha desde"), el mismo de `simulaciones/views.py`. */
export function rotuloDe(campo: string): string {
  if (campo === "desde") return msg("listado.fecha_desde");
  if (campo === "hasta") return msg("listado.fecha_hasta");
  return msg("sim.numero_n", { n: campo.slice(1) });
}

/** "Número 5: El 07 ya está en la combinación" (`sim.error_campo`). */
export function lineaDeError(e: ErrorCampo): string {
  return msg("sim.error_campo", { campo: rotuloDe(e.campo), mensaje: e.mensaje });
}

/** Los errores del `422` en el orden del formulario, uno por campo conocido. */
export function erroresEnOrden(errores: readonly ErrorCampo[]): ErrorCampo[] {
  const porCampo = new Map(errores.map((e) => [e.campo, e.mensaje]));
  return CAMPOS.flatMap((campo) => {
    const mensaje = porCampo.get(campo);
    return mensaje ? [{ campo, mensaje }] : [];
  });
}

/** Resumen de arriba: `role="alert"`, `sim.errores_resumen` y un enlace por campo con error. */
export function ResumenErrores({ errores }: { errores: readonly ErrorCampo[] }) {
  if (errores.length === 0) return null;
  return (
    <Callout variante="danger" rol="alert" texto={msg("sim.errores_resumen")}>
      <ul className="mb-0 pl-5" data-resumen-errores="">
        {errores.map((e) => (
          <li key={e.campo}>
            <a className="inline-flex min-h-6 items-center" href={`#sim-${e.campo}`}>
              {lineaDeError(e)}
            </a>
          </li>
        ))}
      </ul>
    </Callout>
  );
}

export function CombinacionCampos({ campos }: { campos: CampoNumero[] }) {
  const conError = campos.filter((c) => c.error);
  return (
    <fieldset className="campo sim-combinacion" aria-describedby="sim-combinacion-ayuda">
      <legend>{msg("sim.combinacion")}</legend>
      <p className="ayuda" id="sim-combinacion-ayuda">
        {msg("sim.ayuda_combinacion")}
      </p>
      <div className="sim-casilleros">
        {campos.map((c, i) => (
          <div
            key={c.nombre}
            className={c.error ? "campo campo--error" : "campo"}
            data-campo={c.nombre}
          >
            <label htmlFor={`sim-${c.nombre}`}>{msg("sim.numero_n", { n: i + 1 })}</label>
            <input
              type="text"
              inputMode="numeric"
              maxLength={2}
              autoComplete="off"
              className="cifras"
              id={`sim-${c.nombre}`}
              name={c.nombre}
              defaultValue={c.valor}
              // ui/simulacion.css: el casillero escrito se pinta con :not(:placeholder-shown).
              placeholder=" "
              aria-invalid={c.error ? true : undefined}
              aria-describedby={c.error ? `sim-${c.nombre}_error` : undefined}
            />
          </div>
        ))}
      </div>
      {conError.length > 0 ? (
        <ul className="m-0 flex list-none flex-col gap-1 p-0" data-errores-combinacion="">
          {conError.map((c) => (
            <li
              key={c.nombre}
              className="error flex items-start gap-1.5 text-sm"
              id={`sim-${c.nombre}_error`}
            >
              <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
              <span>{lineaDeError({ campo: c.nombre, mensaje: c.error ?? "" })}</span>
            </li>
          ))}
        </ul>
      ) : null}
    </fieldset>
  );
}
