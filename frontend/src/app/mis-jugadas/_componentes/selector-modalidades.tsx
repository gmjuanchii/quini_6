"use client";

/**
 * Modalidades en las que participa la jugada ([001] RN-05, enmienda del 22/12/2026): una o varias
 * casillas, con el mismo marcado que `templates/jugadas/formulario.html`. Con scripts solo se ven
 * las del sorteo elegido; el servidor valida todo.
 */
import { useState } from "react";

import type { components } from "@/api/esquema";
import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

type Modalidad = components["schemas"]["ModalidadBreve"];

/** Las del sorteo elegido; sin sorteo elegido, todas las que tiene algún sorteo de la lista. */
export function modalidadesDe(
  sorteos: { numero: number; modalidades: Modalidad[] }[],
  elegido: string,
): Modalidad[] {
  const sorteo = sorteos.find((s) => String(s.numero) === elegido);
  if (sorteo) return sorteo.modalidades;
  // Primero la lista más larga: conserva el orden de presentación (AC-5.31).
  const listas = sorteos.map((s) => s.modalidades).sort((a, b) => b.length - a.length);
  return [...new Map(listas.flat().map((m) => [m.slug, m])).values()];
}

export function SelectorModalidades({
  opciones,
  iniciales = [],
  error,
}: {
  opciones: Modalidad[];
  iniciales?: string[];
  error?: string;
}) {
  const [marcadas, setMarcadas] = useState(iniciales);
  return (
    <fieldset
      className={cn("campo", error && "campo--error")}
      id="selector-modalidades"
      aria-describedby={cn("modalidades_ayuda", error && "modalidades_error")}
    >
      <legend>{msg("jugada.campo_modalidades")}</legend>
      <p className="ayuda" id="modalidades_ayuda">
        {msg("jugada.ayuda_modalidades")}
      </p>
      {opciones.map(({ slug, nombre }) => (
        <label key={slug} className="casilla" htmlFor={`id_modalidades_${slug}`}>
          <input
            type="checkbox"
            name="modalidades"
            value={slug}
            id={`id_modalidades_${slug}`}
            checked={marcadas.includes(slug)}
            onChange={(e) => {
              const marcar = e.currentTarget.checked;
              setMarcadas((m) => (marcar ? [...m, slug] : m.filter((x) => x !== slug)));
            }}
          />{" "}
          {nombre}
        </label>
      ))}
      {error && (
        <p
          className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
          id="modalidades_error"
        >
          <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
          <span>{error}</span>
        </p>
      )}
    </fieldset>
  );
}
