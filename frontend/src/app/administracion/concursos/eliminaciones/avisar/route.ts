/**
 * Aviso y vuelta a "Administrar sorteos" ([004] HU-10; [003] FR-043, R-31): como las vistas de
 * Django, una eliminación vencida (o de otra sesión) o "Eliminar los seleccionados" sin ninguno
 * marcado vuelven al listado con su aviso (en el segundo caso, con los mismos filtros). Solo admite
 * las claves de esta lista y los parámetros de los filtros, nunca texto libre.
 */
import type { NextRequest } from "next/server";

import { apiServidor } from "@/api/servidor";
import { redireccionRelativa } from "@/lib/redireccion";
import { conParametros } from "@/lib/tablas";

const AVISOS = { "lote.vencido": "error", "elim_lote.ninguno_seleccionado": "error" } as const;
const FILTROS = [
  "anio",
  "numero_desde",
  "numero_hasta",
  "fecha_desde",
  "fecha_hasta",
  "estado",
  "revision",
] as const;

export async function GET(pedido: NextRequest) {
  const parametros = pedido.nextUrl.searchParams;
  const clave = parametros.get("clave") ?? "";
  if (Object.hasOwn(AVISOS, clave)) {
    const api = await apiServidor();
    const tipo = AVISOS[clave as keyof typeof AVISOS];
    await api.POST("/api/v1/avisos/", { body: { tipo, clave, valores: {} } });
  }
  const filtros = Object.fromEntries(
    FILTROS.map((c) => [c, parametros.get(c) ?? ""]).filter(([, v]) => v),
  );
  const consulta = conParametros(filtros);
  return redireccionRelativa(`/administracion/concursos/${consulta === "?" ? "" : consulta}`);
}
