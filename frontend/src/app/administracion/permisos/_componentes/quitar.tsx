/**
 * Confirmación de "Quitar permiso" ([004] AC-4.4, contracts/componentes.md § 3): el mismo contenido
 * que `templates/cuentas/permisos_quitar.html`. Lo usan la página aparte (sin scripts) y el diálogo
 * de la ruta interceptada (con scripts). "Cancelar" tiene el foco inicial; "Quitar permiso" tiene
 * estilo de peligro.
 */
import Link from "next/link";

import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { BotonEnviar } from "@/components/boton-enviar";
import { boton } from "@/components/ui/variantes";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";

import { quitarPermiso } from "../acciones";

export const INICIO = "/administracion/permisos/";

export type Administrador = components["schemas"]["AdministradorDTO"];

/** La cuenta a la que se quitaría el permiso; 404 si no es administradora (como Django). */
export async function cuentaAQuitar(id: string): Promise<Administrador> {
  const api = await apiServidor();
  const { data, response } = await api.GET("/api/v1/admin/permisos/{id}/quitar/", {
    params: { path: { id: Number(id) || 0 } },
  });
  await verificarRespuesta(response);
  if (!data) throw new Error("La API de permisos no respondió");
  return data;
}

export function textoQuitar(cuenta: Administrador): string {
  return msg("permisos.confirmar_quitar", { correo: cuenta.correo });
}

/** La ayuda y el formulario (sin la pregunta, que pone cada contenedor). */
export function CuerpoQuitar({ cuenta }: { cuenta: Administrador }) {
  return (
    <>
      <p>{msg("permisos.confirmar_quitar_ayuda")}</p>
      <form
        action={quitarPermiso.bind(null, cuenta.id)}
        className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end"
        noValidate
      >
        <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
        <Link
          href={INICIO}
          data-cancelar=""
          autoFocus
          className={boton({ variante: "secundario" })}
        >
          {msg("ext.cancelar")}
        </Link>
        <BotonEnviar variante="destructivo" textoTrabajando={msg("form.trabajando_quitar")}>
          {msg("permisos.quitar")}
        </BotonEnviar>
      </form>
    </>
  );
}
