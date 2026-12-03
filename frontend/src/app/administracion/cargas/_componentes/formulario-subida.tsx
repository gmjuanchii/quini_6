"use client";

/**
 * Formulario de subida de "Cargar sorteo" ([004] FR-006, AC-1.1, AC-1.11, AC-1.13): el
 * `SelectorArchivos` y "Revisar archivos" / "Revisando…" ([003] FR-034), enviado con la Server
 * Action `subirArchivos` (`useActionState`). Sin scripts, es un formulario `multipart/form-data`
 * común que la acción procesa igual. Si la sesión venció, "Ingresar" en la misma página ([003]
 * FR-032); los archivos nunca viajan en el token y se eligen de nuevo.
 */
import { useActionState } from "react";

import { AccionesFormulario } from "@/components/acciones-formulario";
import { BotonEnviar } from "@/components/boton-enviar";
import { type LimitesCarga, SelectorArchivos } from "@/components/selector-archivos";
import { SesionVencida } from "@/components/sesion-vencida";
import { useSinConexion } from "@/components/sin-conexion";
import { ESTADO_INICIAL } from "@/lib/acciones-estado";
import { msg } from "@/lib/mensajes";

import { subirArchivos } from "../acciones";

export function FormularioSubida({
  limites,
  clave,
  csrf,
  siguiente,
}: {
  limites: LimitesCarga;
  /** `clave_idempotencia` del formulario mostrado ([003] R-11). */
  clave: string;
  csrf: string;
  siguiente: string;
}) {
  const [estado, accion, enviando] = useActionState(subirArchivos, ESTADO_INICIAL);
  const { formulario, cortarSiSinConexion, aviso } = useSinConexion();
  return (
    <>
      {estado.sesionVencida && (
        <SesionVencida
          pendiente={estado.sesionVencida.pendiente}
          siguiente={siguiente}
          csrf={csrf}
        />
      )}
      <form
        ref={formulario}
        action={accion}
        encType="multipart/form-data"
        noValidate
        className="my-4 grid max-w-2xl gap-4 rounded-card border border-border bg-surface p-4 sm:p-6"
        onSubmit={(e) => {
          cortarSiSinConexion(e);
        }}
      >
        <input type="hidden" name="clave_idempotencia" value={clave} />
        {aviso}
        <SelectorArchivos limites={limites} error={estado.errores.archivos} />
        {/* [005] T081: pie común del formulario. */}
        <AccionesFormulario>
          <BotonEnviar trabajando={enviando} textoTrabajando={msg("form.trabajando_revisar")}>
            {msg("carga.revisar")}
          </BotonEnviar>
        </AccionesFormulario>
      </form>
    </>
  );
}
