"use server";

/**
 * Server Actions de "Administrar permisos" ([004] HU-04, FR-021 a FR-024): llaman a las
 * operaciones de contracts/api.md § 2 "Permisos" con `Idempotency-Key`. Django valida, autoriza y
 * aplica RN-18 (nunca queda la aplicación sin administradores).
 */
import { revalidatePath } from "next/cache";
import { forbidden, notFound, redirect } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import { ejecutarAccion, type EstadoFormulario } from "@/lib/acciones";
import { direccionIngresar } from "@/lib/sesion";

const INICIO = "/administracion/permisos/";

function texto(datos: FormData, nombre: string): string {
  const valor = datos.get(nombre);
  return typeof valor === "string" ? valor : "";
}

/** [004] AC-4.2, AC-4.3: 201 → la misma pantalla con el aviso; 422 → error junto al campo. */
export async function otorgarPermiso(
  _anterior: EstadoFormulario,
  datos: FormData,
): Promise<EstadoFormulario> {
  const estado = await ejecutarAccion(
    datos,
    (api, headers) =>
      api.POST("/api/v1/admin/permisos/", { body: { correo: texto(datos, "correo") }, headers }),
    { destino: INICIO },
  );
  return { ...estado, valores: { correo: texto(datos, "correo") } };
}

/** [004] AC-4.4 a AC-4.6, RN-18: 200 → "Administrar permisos" (o "/" si fue el propio permiso);
 * 409 (último administrador) → aviso y vuelta a "Administrar permisos". */
export async function quitarPermiso(id: number, datos: FormData): Promise<void> {
  const clave = texto(datos, "clave_idempotencia");
  const { response, datos: respuesta } = await llamarApi(
    "POST",
    `/api/v1/admin/permisos/${id}/quitar/`,
    {},
    clave ? { "Idempotency-Key": clave } : {},
  );
  if (response.status === 401) redirect(direccionIngresar(`${INICIO}${id}/quitar/`));
  if (response.status === 403) forbidden();
  if (response.status === 404) notFound();
  revalidatePath("/", "layout");
  if (response.status === 409) redirect(`${INICIO}avisar/?clave=permisos.ultimo_admin`);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  const quitado = respuesta as { era_cuenta_actual?: boolean };
  redirect(quitado.era_cuenta_actual ? "/" : INICIO);
}
