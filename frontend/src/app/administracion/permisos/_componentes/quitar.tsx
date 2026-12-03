/**
 * Confirmación de "Quitar permiso" ([004] AC-4.4, contracts/componentes.md § 3; [005] HU-03, T067,
 * ui/patrones.md § 3.5): la misma Confirmacion que `templates/cuentas/_quitar_contenido.html`. La
 * usan la página aparte (sin scripts) y el diálogo de la ruta interceptada (con scripts, como
 * `children`). "Cancelar" tiene el foco inicial; "Quitar permiso" es destructivo, con icono.
 */
import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { Confirmacion } from "@/components/confirmacion";
import type { Nivel } from "@/components/page-header";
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

/** Ruta y "Volver" a "Administrar permisos" (UX-NAV-04). */
export const NIVELES_QUITAR: Nivel[] = [
  { texto: msg("adm.titulo"), href: "/administracion/" },
  { texto: msg("permisos.titulo"), href: INICIO },
  { texto: msg("permisos.quitar") },
];

/** La quita se puede deshacer otorgando de nuevo el permiso: aviso `info` (RN-09). */
export function ConfirmacionQuitar({ cuenta }: { cuenta: Administrador }) {
  return (
    <Confirmacion
      titulo={msg("permisos.confirmar_quitar", { correo: cuenta.correo })}
      datos={[{ rotulo: msg("permisos.col_cuenta"), valor: cuenta.correo, usuario: true }]}
      consecuencia={{ variante: "info", texto: msg("permisos.confirmar_quitar_ayuda") }}
      accion={{
        texto: msg("permisos.quitar"),
        variante: "destructivo",
        icono: "trash-2",
        trabajando: msg("form.trabajando_quitar"),
      }}
      cancelar={INICIO}
      accionFormulario={quitarPermiso.bind(null, cuenta.id)}
    >
      <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
    </Confirmacion>
  );
}
