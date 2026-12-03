"use client";

/**
 * "Otorgar permiso" ([004] AC-4.2, AC-4.3): el correo de la cuenta y "Otorgar permiso" /
 * "Otorgando…", enviado con la Server Action `otorgarPermiso`. Sin scripts, un formulario común
 * que la acción procesa igual; el error de Django queda junto al campo.
 */
import { useActionState } from "react";

import { AccionesFormulario } from "@/components/acciones-formulario";
import { BotonEnviar } from "@/components/boton-enviar";
import { Field } from "@/components/field";
import { SesionVencida } from "@/components/sesion-vencida";
import { ESTADO_INICIAL } from "@/lib/acciones-estado";
import { msg } from "@/lib/mensajes";

import { otorgarPermiso } from "../acciones";

export function FormularioOtorgar({
  clave,
  csrf,
  siguiente,
}: {
  clave: string;
  csrf: string;
  siguiente: string;
}) {
  const [estado, accion, enviando] = useActionState(otorgarPermiso, ESTADO_INICIAL);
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
        action={accion}
        noValidate
        className="grid max-w-xl gap-4 rounded-card border border-border bg-surface p-4 sm:p-6"
      >
        <input type="hidden" name="clave_idempotencia" value={clave} />
        <Field id="id_correo" etiqueta={msg("permisos.correo")} error={estado.errores.correo}>
          <input
            type="email"
            name="correo"
            autoComplete="off"
            spellCheck={false}
            defaultValue={estado.valores?.correo ?? ""}
            className="control"
          />
        </Field>
        {/* [005] T082, UX-ACC-03: pie común (la acción a todo el ancho a 360 px). */}
        <AccionesFormulario>
          <BotonEnviar trabajando={enviando} textoTrabajando={msg("form.trabajando_otorgar")}>
            {msg("permisos.otorgar")}
          </BotonEnviar>
        </AccionesFormulario>
      </form>
    </>
  );
}
