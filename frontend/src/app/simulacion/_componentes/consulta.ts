/**
 * La consulta de la simulación en la dirección ([006] R-08, HU-05, T048). Sin reglas de la
 * simulación: Django valida y simula; aquí solo se arma lo que la página necesita para enlazar.
 */
import type { components } from "@/api/esquema";
import { dosDigitos } from "@/lib/formato";
import type { Parametros } from "@/lib/tablas";

type ConsultaSimulada = components["schemas"]["ConsultaSimulada"];

const NUMEROS = ["n1", "n2", "n3", "n4", "n5", "n6"] as const;

/**
 * R-08: la dirección trae una consulta (válida o con errores) si tiene alguno de `n1`…`n6`, la misma
 * condición que `dominio.simulacion.leer_consulta` (AC-1.10). Con consulta, la página no se indexa;
 * `/simulacion/` sola, sí (como `hay_consulta` de `simulaciones/views.py`).
 */
export function hayConsulta(parametros: Record<string, string | string[] | undefined>): boolean {
  return NUMEROS.some((n) => parametros[n] !== undefined);
}

/**
 * Lo que conservan los enlaces de página (AC-5.1, AC-5.5): la consulta normalizada que devolvió la
 * API, `n1`…`n6` en el orden ingresado y en dos dígitos y el período en `AAAA-MM-DD` (sin las fechas
 * que no se pidieron), como `quini6.tablas.parametros_de` en Django.
 */
export function parametrosDeConsulta(consulta: ConsultaSimulada): Parametros {
  return {
    ...Object.fromEntries(consulta.numeros.map((n, i) => [`n${i + 1}`, dosDigitos(n)])),
    desde: consulta.desde ?? undefined,
    hasta: consulta.hasta ?? undefined,
  };
}
