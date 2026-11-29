"use server";

/**
 * Server Actions de "Cargar sorteo" ([004] FR-006, FR-009, FR-014, R-17): reenvían los archivos a
 * `POST /api/v1/admin/cargas/` en `multipart/form-data` (`llamarApiMultipart`) y la confirmación a
 * `POST …/{id}/confirmar/`, con `Idempotency-Key`. Funcionan sin scripts: el navegador envía el
 * formulario a la acción. Django valida, autoriza y decide todo.
 */
import { revalidatePath } from "next/cache";
import { forbidden, redirect } from "next/navigation";

import { llamarApi, llamarApiMultipart } from "@/api/servidor";
import type { EstadoFormulario, Problema } from "@/lib/acciones";
import { msg } from "@/lib/mensajes";
import { direccionIngresar, rutaActual } from "@/lib/sesion";

const INICIO = "/administracion/cargas/";

function cabeceraIdempotencia(datos: FormData): Record<string, string> {
  const clave = datos.get("clave_idempotencia");
  return typeof clave === "string" && clave ? { "Idempotency-Key": clave } : {};
}

/** [004] FR-006, FR-007, AC-1.11: éxito → la revisión previa; 422/413 → error junto al campo. */
export async function subirArchivos(
  _anterior: EstadoFormulario,
  datos: FormData,
): Promise<EstadoFormulario> {
  const envio = new FormData();
  for (const valor of datos.getAll("archivos")) {
    // Sin archivos elegidos, el navegador envía uno vacío y sin nombre: no se reenvía.
    if (valor instanceof File && (valor.size > 0 || valor.name)) envio.append("archivos", valor);
  }
  const { response, datos: respuesta } = await llamarApiMultipart(
    "/api/v1/admin/cargas/",
    envio,
    cabeceraIdempotencia(datos),
  );
  const problema = (respuesta ?? {}) as Problema & { id?: number };
  if (response.status === 201 && problema.id) {
    revalidatePath("/", "layout");
    redirect(`${INICIO}${problema.id}/`);
  }
  if (response.status === 401) {
    return {
      errores: {},
      sesionVencida: { pendiente: problema.pendiente ?? null, siguiente: await rutaActual() },
    };
  }
  if (response.status === 403) forbidden();
  if (response.status === 413) return { errores: { archivos: msg("carga.lote_excedido") } };
  if (response.status === 422) {
    const errores: Record<string, string> = {};
    for (const e of problema.errores ?? []) {
      const campo = e.campo ?? "";
      errores[campo] = errores[campo] ? `${errores[campo]} ${e.mensaje}` : e.mensaje;
    }
    return { errores, general: problema.detail };
  }
  throw new Error(`La API respondió ${response.status}`);
}

/** [004] FR-009, AC-1.10: idempotente; una revisión vencida → "Cargar sorteo" con el aviso. */
export async function confirmarCarga(id: number, datos: FormData): Promise<void> {
  const { response } = await llamarApi(
    "POST",
    `/api/v1/admin/cargas/${id}/confirmar/`,
    {},
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(`${INICIO}${id}/`));
  if (response.status === 403) forbidden();
  revalidatePath("/", "layout");
  if (response.status === 404) redirect(`${INICIO}avisar/?clave=carga.revision_vencida`);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  redirect(`${INICIO}${id}/`);
}
