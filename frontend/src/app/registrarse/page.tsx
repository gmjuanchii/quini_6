/**
 * Crear cuenta en Next.js ([001] AC-3.1 a AC-3.3; [003] HU-06, FR-031, pantalla 5): el mismo
 * contenido que `templates/cuentas/registrarse.html`. Al crearla, Django ingresa con la cuenta nueva.
 *
 * Rediseño del 09/12/2026 (interface-design): la misma boleta con talón que Ingresar. La grilla del
 * talón trae 6 huecos que se marcan con el resaltador a medida que la contraseña cumple sus
 * requisitos y la repetida coincide (solo CSS, ui/cuenta.css); la hoja tiene el formulario con la
 * lista de requisitos y la contraseña repetida.
 */
import type { Metadata } from "next";
import { cookies } from "next/headers";
import { preload } from "react-dom";

import { msg } from "@/lib/mensajes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";

import { crearCuenta } from "../ingresar/acciones";
import { Alternativa } from "../ingresar/_componentes/alternativa";
import { CASILLEROS } from "../ingresar/_componentes/casilleros";
import { FormularioCuenta } from "../ingresar/_componentes/formulario-cuenta";

export const metadata: Metadata = { title: msg("rot.crear_cuenta") };

function uno(valor: string | string[] | undefined): string {
  return (Array.isArray(valor) ? valor[0] : valor) ?? "";
}

export default async function Registrarse({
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
      <div className="ingreso ingreso--registro" data-tarjeta-cuenta="">
        <div className="ingreso__talon">
          <h1 className="ingreso__titulo">{msg("rot.crear_cuenta")}</h1>
          <p className="ingreso__bajada">{msg("rot.crear_cuenta_intro")}</p>
          <div className="ingreso__grilla" aria-hidden="true">
            {CASILLEROS.map((hueco, i) => (
              <span key={i} data-hueco={hueco ? "" : undefined} />
            ))}
          </div>
        </div>
        <div className="ingreso__hoja">
          <FormularioCuenta
            accion={crearCuenta}
            registro
            siguiente={seguro || undefined}
            clave={nuevaClaveIdempotencia()}
            csrf={csrf}
            className="ingreso__formulario"
          />
          <Alternativa
            texto={msg("cuenta.ir_a_ingreso")}
            href={seguro ? `/ingresar/?next=${encodeURIComponent(seguro)}` : "/ingresar/"}
            className="ingreso__alternativa"
          />
        </div>
      </div>
    </div>
  );
}
