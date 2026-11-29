/**
 * Aviso y vuelta a "Administrar sorteos" ([004] AC-8.4, contracts/rutas.md § 5; [003] FR-043, R-31):
 * como la vista HTML de Django, un lote vencido (o de otra sesión) vuelve al listado con el aviso
 * `lote.vencido`. Una acción de Next.js redirige aquí, que agrega el aviso y redirige (relativa).
 * Solo admite las claves de esta lista, nunca texto libre.
 */
import type { NextRequest } from "next/server";

import { apiServidor } from "@/api/servidor";
import { redireccionRelativa } from "@/lib/redireccion";

const AVISOS = { "lote.vencido": "error" } as const;

export async function GET(pedido: NextRequest) {
  const clave = pedido.nextUrl.searchParams.get("clave") ?? "";
  if (Object.hasOwn(AVISOS, clave)) {
    const api = await apiServidor();
    const tipo = AVISOS[clave as keyof typeof AVISOS];
    await api.POST("/api/v1/avisos/", { body: { tipo, clave, valores: {} } });
  }
  return redireccionRelativa("/administracion/concursos/");
}
