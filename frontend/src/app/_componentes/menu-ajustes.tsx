/**
 * Panel del botón "Menú" (ui/patrones.md § 4.2, 09/12/2026): selector de tema y ayuda con preguntas
 * frecuentes. Mismo marcado que `templates/ui/_menu_ajustes.html`; las preguntas son `<details>`
 * nativos, así que funcionan sin scripts.
 */
import { Icono } from "@/components/icono";
import { msg, type ClaveMensaje } from "@/lib/mensajes";
import type { Tema } from "@/lib/tema";

import { ThemeSelect } from "./theme-select";

const PREGUNTAS: { pregunta: ClaveMensaje; respuesta: ClaveMensaje }[] = [
  { pregunta: "ayuda.que_es", respuesta: "ayuda.que_es_texto" },
  { pregunta: "ayuda.sorteo", respuesta: "ayuda.sorteo_texto" },
  { pregunta: "ayuda.estadisticas", respuesta: "ayuda.estadisticas_texto" },
  { pregunta: "ayuda.cuenta", respuesta: "ayuda.cuenta_texto" },
  { pregunta: "ayuda.fuente", respuesta: "ayuda.fuente_texto" },
];

export function MenuAjustes({ tema, ruta }: { tema: Tema; ruta: string }) {
  return (
    <div className="menu-ajustes__caja">
      <ThemeSelect actual={tema} ruta={ruta} />
      <section className="ayuda-q" aria-labelledby="ayuda-titulo">
        <p id="ayuda-titulo" className="ayuda-q__titulo">
          {msg("ayuda.titulo")}
        </p>
        {PREGUNTAS.map((p) => (
          <details key={p.pregunta}>
            <summary>
              {msg(p.pregunta)}
              <Icono nombre="chevron-down" className="size-4 shrink-0" />
            </summary>
            <p>{msg(p.respuesta)}</p>
          </details>
        ))}
      </section>
    </div>
  );
}
