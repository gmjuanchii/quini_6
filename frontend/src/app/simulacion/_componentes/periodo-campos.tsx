/**
 * "Período (opcional)" de la simulación ([006] T043, T039; ui/patrones.md § 5.6 y § 3.3): `fieldset`
 * siempre desplegado con "Fecha desde" y "Fecha hasta" (`<input type="date">` del navegador, sin
 * `showPicker()`, D-27), en la misma fila desde 768 px; el error de cada fecha va junto a su campo,
 * con `aria-invalid` y `aria-describedby`. Componente de servidor con el mismo marcado que
 * `templates/simulaciones/_campo_fecha.html`.
 */
import { Icono } from "@/components/icono";
import { aIso } from "@/lib/fechas";
import { msg } from "@/lib/mensajes";

import { rotuloDe } from "./combinacion-campos";

export type CampoFecha = { nombre: "desde" | "hasta"; valor: string; error?: string };

/**
 * Valor de "Fecha desde" / "Fecha hasta" en el formulario, el mismo que da `simulaciones/views.py`:
 * - con una consulta válida, la fecha de la API (`AAAA-MM-DD`, o vacía si no se pidió);
 * - con un `422`, lo escrito en la dirección, en `AAAA-MM-DD` si es una fecha válida ([006] RN-08
 *   admite `dd/mm/aaaa`, pero el `<input type="date">` descarta todo lo que no sea `AAAA-MM-DD`:
 *   el período se perdería, AC-3.6, FR-003) y tal cual si no lo es;
 * - sin consulta (sin `n1`…`n6`, AC-1.10), vacía aunque la dirección traiga fechas.
 */
export function valorDeFecha({
  nombre,
  consulta,
  direccion,
  conErrores,
}: {
  nombre: CampoFecha["nombre"];
  /** `consulta` de la respuesta `200`; `null` sin consulta o con errores. */
  consulta: { desde?: string | null; hasta?: string | null } | null;
  /** El parámetro de la dirección, tal cual. */
  direccion: string | undefined;
  /** La API respondió `422`. */
  conErrores: boolean;
}): string {
  if (consulta) return consulta[nombre] ?? "";
  if (!conErrores) return "";
  return aIso(direccion) || (direccion ?? "");
}

function CampoFechaSimulacion({ f }: { f: CampoFecha }) {
  return (
    <div
      className={
        f.error
          ? "campo campo--error flex min-w-0 flex-col gap-1.5"
          : "campo flex min-w-0 flex-col gap-1.5"
      }
      data-campo={f.nombre}
    >
      <label htmlFor={`sim-${f.nombre}`}>{rotuloDe(f.nombre)}</label>
      <input
        type="date"
        id={`sim-${f.nombre}`}
        name={f.nombre}
        defaultValue={f.valor}
        autoComplete="off"
        aria-invalid={f.error ? true : undefined}
        aria-describedby={f.error ? `sim-${f.nombre}_error` : undefined}
      />
      {f.error ? (
        <p className="error flex items-start gap-1.5 text-sm" id={`sim-${f.nombre}_error`}>
          <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
          <span>{f.error}</span>
        </p>
      ) : null}
    </div>
  );
}

export function PeriodoCampos({ desde, hasta }: { desde: CampoFecha; hasta: CampoFecha }) {
  return (
    <fieldset className="campo sim-periodo" aria-describedby="sim-periodo-ayuda">
      <legend>{msg("sim.periodo")}</legend>
      <p className="ayuda" id="sim-periodo-ayuda">
        {msg("sim.ayuda_periodo")}
      </p>
      <div className="sim-periodo__campos">
        <CampoFechaSimulacion f={desde} />
        <CampoFechaSimulacion f={hasta} />
      </div>
    </fieldset>
  );
}
