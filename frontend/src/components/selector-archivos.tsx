"use client";

/**
 * SelectorArchivos ([004] FR-006, AC-1.1, AC-1.11, AC-1.13, contracts/componentes.md § 1): el mismo
 * marcado que `templates/ui/_selector_archivos.html`. Sin scripts, el control nativo del navegador.
 * Con scripts: la lista "Archivos elegidos" (nombre y tamaño) en una región `aria-live="polite"` y la
 * validación previa de los límites con los textos del catálogo, sin subir nada; al enviar con un
 * límite excedido, el envío se corta y el foco vuelve al campo. Django repite todo (R-13).
 * [005] AC-4.3, R-22, T081: el `<label>` envuelve rótulo, ayuda y control y dibuja un área con
 * borde punteado (`.selector-archivos` de ui/dominio.css); el control se nombra con el rótulo.
 */
import { useEffect, useRef, useState } from "react";

import { idsDe } from "@/components/field";
import { Icono } from "@/components/icono";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

export type LimitesCarga = { archivos: number; bytes_archivo: number; bytes_lote: number };

const tamano = new Intl.NumberFormat("es-AR", {
  style: "unit",
  unit: "kilobyte",
  maximumFractionDigits: 1,
});

export function formatoTamano(bytes: number): string {
  return tamano.format(bytes / 1024);
}

/** El primer límite excedido con su texto del catálogo, o `""` (mismo orden que Django). */
export function validarArchivos(
  archivos: { name: string; size: number }[],
  limites: LimitesCarga,
): string {
  const total = archivos.reduce((suma, a) => suma + a.size, 0);
  if (archivos.length > limites.archivos || total > limites.bytes_lote) {
    return msg("carga.lote_excedido");
  }
  const grande = archivos.find((a) => a.size > limites.bytes_archivo);
  return grande ? msg("carga.archivo_excedido", { nombre: grande.name }) : "";
}

const AYUDA = msg("carga.archivos_ayuda");

export function SelectorArchivos({
  id = "id_archivos",
  limites,
  error,
}: {
  id?: string;
  limites: LimitesCarga;
  /** Error del servidor (422/413) junto al campo. */
  error?: string;
}) {
  const campo = useRef<HTMLInputElement>(null);
  const [elegidos, setElegidos] = useState<{ name: string; size: number }[]>([]);
  const [previo, setPrevio] = useState("");
  const mensajeError = previo || error || "";

  useEffect(() => {
    const formulario = campo.current?.form;
    if (!formulario) return;
    const alEnviar = (evento: Event) => {
      const texto = validarArchivos(Array.from(campo.current?.files ?? []), limites);
      if (texto) {
        evento.preventDefault();
        evento.stopImmediatePropagation();
        setPrevio(texto);
        campo.current?.focus();
      }
    };
    formulario.addEventListener("submit", alEnviar, true);
    return () => formulario.removeEventListener("submit", alEnviar, true);
  }, [limites]);

  return (
    <div
      data-selector-archivos=""
      data-max-archivos={limites.archivos}
      data-max-bytes-archivo={limites.bytes_archivo}
      data-max-bytes-lote={limites.bytes_lote}
      className="flex flex-col gap-3"
    >
      <div
        className={cn("campo flex flex-col gap-1.5", mensajeError && "campo--error")}
        data-campo="archivos"
      >
        <label htmlFor={id} className="selector-archivos">
          <span className="font-medium" id={`${id}_rotulo`}>
            {msg("carga.archivos")}
          </span>
          <span className="ayuda text-sm text-muted-foreground" id={`${id}_ayuda`}>
            {AYUDA}
          </span>
          <input
            ref={campo}
            id={id}
            type="file"
            name="archivos"
            multiple
            accept=".csv,text/csv"
            aria-labelledby={`${id}_rotulo`}
            aria-describedby={idsDe(id, AYUDA, mensajeError || undefined)}
            aria-invalid={mensajeError ? true : undefined}
            onChange={(e) => {
              const archivos = Array.from(e.currentTarget.files ?? []);
              setElegidos(archivos.map((a) => ({ name: a.name, size: a.size })));
              setPrevio(validarArchivos(archivos, limites));
            }}
          />
        </label>
        <p
          id={`${id}_error`}
          className="error flex items-start gap-1.5 text-sm font-medium text-danger-text"
          hidden={!mensajeError}
        >
          <Icono nombre="circle-x" className="mt-0.5 size-4 shrink-0" />
          <span data-texto-error="">{mensajeError}</span>
        </p>
      </div>
      <div data-archivos-elegidos="" aria-live="polite" className="text-sm">
        <p className="m-0 font-medium" hidden={elegidos.length === 0} data-titulo-elegidos="">
          {msg("carga.elegidos")}
        </p>
        <ul className="m-0 flex list-none flex-col gap-1 p-0" data-lista-elegidos="">
          {elegidos.map((a, i) => (
            <li key={`${i}-${a.name}`}>
              {a.name} ({formatoTamano(a.size)})
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
