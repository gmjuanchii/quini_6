/**
 * Aviso y vuelta a "Cargar sorteo" ([004] contracts/rutas.md § 1; [003] FR-043, R-31): como la
 * vista HTML de Django, una revisión previa vencida (o de otra sesión) vuelve a "Cargar sorteo" con
 * el aviso `carga.revision_vencida`. Una página o una acción de Next.js redirige aquí, que agrega el
 * aviso y redirige (303, relativa). Solo admite las claves de esta lista, nunca texto libre.
 */
import type { NextRequest } from "next/server";

import { apiServidor } from "@/api/servidor";
import { redireccionRelativa } from "@/lib/redireccion";

const INICIO = "/administracion/cargas/";

/** Avisos permitidos: clave del catálogo → tipo (RN-09 de [003]). */
const AVISOS = { "carga.revision_vencida": "error" } as const;

export async function GET(pedido: NextRequest) {
  const clave = pedido.nextUrl.searchParams.get("clave") ?? "";
  if (Object.hasOwn(AVISOS, clave)) {
    const api = await apiServidor();
    const tipo = AVISOS[clave as keyof typeof AVISOS];
    await api.POST("/api/v1/avisos/", { body: { tipo, clave, valores: {} } });
  }
  return redireccionRelativa(INICIO);
}
