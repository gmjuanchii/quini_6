"use client";

/**
 * SelectorArchivos ([004] FR-006, AC-1.1, AC-1.11, AC-1.13, contracts/componentes.md § 1): el mismo
 * marcado que `templates/ui/_selector_archivos.html`. Sin scripts, el control nativo del navegador.
 * Con scripts: la lista "Archivos elegidos" (nombre y tamaño) en una región `aria-live="polite"` y la
 * validación previa de los límites con los textos del catálogo, sin subir nada; al enviar con un
 * límite excedido, el envío se corta y el foco vuelve al campo. Django repite todo (R-13).
 */
import { useEffect, useRef, useState } from "react";

import { Field } from "@/components/field";
import { msg } from "@/lib/mensajes";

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
      <Field
        id={id}
        etiqueta={msg("carga.archivos")}
        ayuda={msg("carga.archivos_ayuda")}
        error={previo || error}
      >
        <input
          ref={campo}
          type="file"
          name="archivos"
          multiple
          accept=".csv,text/csv"
          className="control"
          onChange={(e) => {
            const archivos = Array.from(e.currentTarget.files ?? []);
            setElegidos(archivos.map((a) => ({ name: a.name, size: a.size })));
            setPrevio(validarArchivos(archivos, limites));
          }}
        />
      </Field>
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
