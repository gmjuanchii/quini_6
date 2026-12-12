"use server";

/**
 * Server Actions de la ampliación de "Administrar sorteos" ([004] HU-08, HU-09, R-27): preparar y
 * confirmar la publicación de los sorteos filtrados y eliminar un sorteo, con `Idempotency-Key`.
 * Funcionan sin scripts (el navegador envía el formulario a la acción). Django valida, autoriza y
 * decide todo; los errores vuelven a la misma página por un parámetro de la dirección, con los
 * textos que da Django (nunca texto libre).
 */
import { revalidatePath } from "next/cache";
import { forbidden, redirect } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import type { Problema } from "@/lib/acciones";
import { direccionIngresar } from "@/lib/sesion";
import { conParametros } from "@/lib/tablas";
import { rutaVolver } from "@/lib/volver";

const BASE = "/administracion/concursos";
const API = "/api/v1/admin/sorteos";
const FILTROS = [
  "anio",
  "numero_desde",
  "numero_hasta",
  "fecha_desde",
  "fecha_hasta",
  "estado",
  "revision",
] as const;

function cabeceraIdempotencia(datos: FormData): Record<string, string> {
  const clave = datos.get("clave_idempotencia");
  return typeof clave === "string" && clave ? { "Idempotency-Key": clave } : {};
}

/** [004] FR-034, FR-035: prepara el lote con los filtros vigentes → la confirmación. */
export async function prepararLote(datos: FormData): Promise<void> {
  const filtros: Record<string, string> = {};
  for (const campo of FILTROS) {
    const valor = datos.get(campo);
    if (typeof valor === "string" && valor) filtros[campo] = valor;
  }
  const { response, datos: respuesta } = await llamarApi(
    "POST",
    `${API}/publicaciones/`,
    { filtros },
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(`${BASE}/`));
  if (response.status === 403) forbidden();
  if (response.status === 422) redirect(`${BASE}/${conParametros(filtros)}`);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  revalidatePath("/", "layout");
  redirect(`${BASE}/publicaciones/${(respuesta as { id: number }).id}/`);
}

/** [004] AC-8.3, AC-8.4, AC-8.9: idempotente; sin cotejo → la página con el error. */
export async function confirmarLote(id: number, datos: FormData): Promise<void> {
  const pagina = `${BASE}/publicaciones/${id}/`;
  const { response, datos: respuesta } = await llamarApi(
    "POST",
    `${API}/publicaciones/${id}/confirmar/`,
    { cotejo: datos.get("cotejo") === "on", advertencias: datos.get("advertencias") === "on" },
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(pagina));
  if (response.status === 403) forbidden();
  if (response.status === 404) redirect(`${BASE}/publicaciones/avisar/?clave=lote.vencido`);
  if (response.status === 422) {
    const error = (respuesta as Problema).errores?.[0];
    redirect(`${pagina}?error=${error?.campo === "cotejo" ? "cotejo" : "ninguno"}`);
  }
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  revalidatePath("/", "layout");
  redirect(pagina);
}

/** [004] AC-9.3, AC-9.4, AC-9.7, AC-9.9: elimina y vuelve a `volver` con el aviso de Django. */
export async function eliminarSorteo(numero: number, datos: FormData): Promise<void> {
  const volver = rutaVolver(String(datos.get("volver") ?? ""));
  const pagina = `${BASE}/${numero}/eliminar/?${new URLSearchParams({ volver }).toString()}`;
  const confirmado = datos.get("numero_confirmado");
  const { response } = await llamarApi(
    "POST",
    `${API}/${numero}/eliminar/`,
    { numero_confirmado: typeof confirmado === "string" && confirmado ? confirmado : null },
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(pagina));
  if (response.status === 403) forbidden();
  if (response.status === 422) redirect(`${pagina}&error=numero`);
  if (response.status === 409) redirect(`${pagina}&error=en_uso`);
  revalidatePath("/", "layout");
  if (response.status === 404) redirect(`${BASE}/${numero}/`);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  redirect(volver);
}

/**
 * [004] HU-10, D-25: prepara la eliminación de los sorteos marcados (`alcance=seleccion`, casillas
 * `numeros` del formulario `eliminar-seleccion`) o de todos los filtrados → la confirmación. Sin
 * ninguno marcado vuelve al listado con el aviso de Django.
 */
export async function prepararEliminacion(datos: FormData): Promise<void> {
  const filtros: Record<string, string> = {};
  for (const campo of FILTROS) {
    const valor = datos.get(campo);
    if (typeof valor === "string" && valor) filtros[campo] = valor;
  }
  const numeros =
    datos.get("alcance") === "seleccion"
      ? datos
          .getAll("numeros")
          .map((n) => Number(n))
          .filter((n) => Number.isInteger(n) && n > 0)
      : null;
  const { response, datos: respuesta } = await llamarApi(
    "POST",
    `${API}/eliminaciones/`,
    { filtros, numeros },
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(`${BASE}/`));
  if (response.status === 403) forbidden();
  if (response.status === 422) {
    const vacia = (respuesta as Problema).errores?.some((e) => e.campo === "numeros");
    if (vacia) {
      const consulta = new URLSearchParams({ clave: "elim_lote.ninguno_seleccionado", ...filtros });
      redirect(`${BASE}/eliminaciones/avisar/?${consulta.toString()}`);
    }
    redirect(`${BASE}/${conParametros(filtros)}`);
  }
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  revalidatePath("/", "layout");
  redirect(`${BASE}/eliminaciones/${(respuesta as { id: number }).id}/`);
}

/** [004] AC-10.4, AC-10.7: idempotente; ninguno eliminable → la página con el error. */
export async function confirmarEliminacion(id: number, datos: FormData): Promise<void> {
  const pagina = `${BASE}/eliminaciones/${id}/`;
  const { response } = await llamarApi(
    "POST",
    `${API}/eliminaciones/${id}/confirmar/`,
    {},
    cabeceraIdempotencia(datos),
  );
  if (response.status === 401) redirect(direccionIngresar(pagina));
  if (response.status === 403) forbidden();
  if (response.status === 404) redirect(`${BASE}/eliminaciones/avisar/?clave=lote.vencido`);
  if (response.status === 422) redirect(`${pagina}?error=ninguno`);
  if (!response.ok) throw new Error(`La API respondió ${response.status}`);
  revalidatePath("/", "layout");
  redirect(pagina);
}
