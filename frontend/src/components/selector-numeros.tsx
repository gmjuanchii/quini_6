"use client";

/**
 * Selector de los seis números de una jugada ([001] R-10, AC-4.2 a AC-4.6; [003] FR-041, T190): el
 * mismo comportamiento que `static/js/selector-numeros.js`. Sin scripts son las casillas comunes del
 * formulario (el servidor valida todo). Con scripts: contador "Faltan N números" y no deja marcar más
 * de seis. Textos del catálogo (`jugada.faltan`, `jugada.exactamente_seis`).
 */
import { useState } from "react";

import { useHidratado } from "@/lib/hidratado";
import { Icono } from "@/components/icono";
import { dosDigitos } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

export const MAXIMO = 6;
const OPCIONES = Array.from({ length: 46 }, (_, n) => dosDigitos(n));

export function SelectorNumeros({
  iniciales = [],
  errores = [],
}: {
  iniciales?: string[];
  errores?: string[];
}) {
  const hidratado = useHidratado();
  const [marcados, setMarcados] = useState<string[]>(iniciales.map((n) => dosDigitos(Number(n))));
  const [mensaje, setMensaje] = useState("");
  const faltan = MAXIMO - marcados.length;

  const alternar = (numero: string, marcar: boolean) => {
    if (marcar && marcados.length >= MAXIMO) {
      setMensaje(msg("jugada.exactamente_seis"));
      return;
    }
    setMensaje("");
    setMarcados((m) => (marcar ? [...m, numero] : m.filter((x) => x !== numero)));
  };

  return (
    <fieldset
      className={cn("campo", errores.length > 0 && "campo--error")}
      id="selector-numeros"
      aria-describedby={errores.length > 0 ? "numeros_error" : undefined}
    >
      <legend>{msg("jugada.elegir_numeros")}</legend>
      <p className="ayuda" id="contador-numeros" aria-live="polite">
        {hidratado
          ? faltan > 0
            ? msgCantidad("jugada.faltan", faltan)
            : msg("rot.seis_elegidos")
          : ""}
      </p>
      {errores.length > 0 && (
        <div id="numeros_error">
          {errores.map((e) => (
            <p
              key={e}
              className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
            >
              <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
              <span>{e}</span>
            </p>
          ))}
        </div>
      )}
      <div className="grilla-numeros">
        {OPCIONES.map((n) => (
          <label key={n} htmlFor={`id_numeros_${Number(n)}`}>
            <input
              type="checkbox"
              name="numeros"
              value={n}
              id={`id_numeros_${Number(n)}`}
              checked={marcados.includes(n)}
              onChange={(e) => alternar(n, e.currentTarget.checked)}
            />
            <span>{n}</span>
          </label>
        ))}
      </div>
      <p
        className="error"
        id="mensaje-selector"
        aria-live="polite"
        role={hidratado ? "status" : undefined}
      >
        {mensaje}
      </p>
    </fieldset>
  );
}
