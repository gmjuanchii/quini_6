/**
 * Ingresar en Next.js ([001] AC-3.4 a AC-3.7; [003] HU-06, FR-040, R-19, pantalla 5): el mismo
 * contenido que `templates/cuentas/ingresar.html`. Al ingresar, Django fija la sesión compartida y
 * la persona vuelve a `next` (solo rutas del sitio, FR-017).
 *
 * Rediseño del 09/12/2026 (interface-design): la boleta con talón. El talón lleva el título, la
 * bajada y la grilla decorativa de 46 casilleros con 6 resaltados (sin números: RN-47); la hoja, el
 * formulario y "Crear cuenta". Estilos en ui/cuenta.css y ui/papel.css (la raíz toma la paleta con
 * `:has(.pagina-cuenta)`).
 */
import type { Metadata } from "next";
import { cookies } from "next/headers";
import { preload } from "react-dom";

import { msg } from "@/lib/mensajes";

import { ingresar } from "./acciones";
import { Alternativa } from "./_componentes/alternativa";
import { FormularioCuenta } from "./_componentes/formulario-cuenta";

export const metadata: Metadata = { title: msg("rot.ingresar") };

/** Casilleros marcados del talón: los mismos que `CASILLEROS_TALON` de cuentas/views.py. */
const MARCADOS = new Set([4, 11, 19, 26, 33, 41]);
const CASILLEROS = Array.from({ length: 46 }, (_, i) => MARCADOS.has(i));

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[0] : valor) ?? "";
}

export default async function Ingresar({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const siguiente = uno((await searchParams).next);
  const seguro = siguiente.startsWith("/") && !siguiente.startsWith("//") ? siguiente : "";
  const csrf = (await cookies()).get("csrftoken")?.value ?? "";
  // Tipografía del título (ui/papel.css), precargada como en la plantilla de Django.
  preload("/static/fuentes/archivo-latin.woff2", {
    as: "font",
    type: "font/woff2",
    crossOrigin: "anonymous",
  });
  return (
    <div className="pagina-cuenta">
      <div className="ingreso" data-tarjeta-cuenta="">
        <div className="ingreso__talon">
          <h1 className="ingreso__titulo">{msg("rot.ingresar")}</h1>
          <p className="ingreso__bajada">{msg("cuenta.ingresar_bajada")}</p>
          <div className="ingreso__grilla" aria-hidden="true">
            {CASILLEROS.map((marcado, i) => (
              <span key={i} data-marcado={marcado ? "" : undefined} />
            ))}
          </div>
        </div>
        <div className="ingreso__hoja">
          <FormularioCuenta
            accion={ingresar}
            siguiente={seguro || undefined}
            csrf={csrf}
            className="ingreso__formulario"
          />
          <Alternativa
            texto={msg("cuenta.ir_a_registro")}
            href={seguro ? `/registrarse/?next=${encodeURIComponent(seguro)}` : "/registrarse/"}
            className="ingreso__alternativa"
          />
        </div>
      </div>
    </div>
  );
}
