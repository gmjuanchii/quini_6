/**
 * Aviso y vuelta a "Administrar permisos" ([004] RN-18; [003] FR-043, R-31): quitar el permiso al
 * último administrador se rechaza con `permisos.ultimo_admin`, como en la vista HTML de Django. La
 * acción redirige aquí, que agrega el aviso y redirige (303, relativa). Solo admite esa clave.
 */
import type { NextRequest } from "next/server";

import { apiServidor } from "@/api/servidor";
import { redireccionRelativa } from "@/lib/redireccion";

const INICIO = "/administracion/permisos/";

const AVISOS = { "permisos.ultimo_admin": "error" } as const;

export async function GET(pedido: NextRequest) {
  const clave = pedido.nextUrl.searchParams.get("clave") ?? "";
  if (Object.hasOwn(AVISOS, clave)) {
    const api = await apiServidor();
    const tipo = AVISOS[clave as keyof typeof AVISOS];
    await api.POST("/api/v1/avisos/", { body: { tipo, clave, valores: {} } });
  }
  return redireccionRelativa(INICIO);
}
