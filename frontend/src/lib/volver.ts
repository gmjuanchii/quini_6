import { aIso } from "./fechas";

/**
 * "Volver a sorteos" ([004] R-21, AC-6.7): la misma regla que `quini6.navegacion.ruta_volver`.
 * Solo se acepta una ruta relativa propia bajo `/administracion/concursos/` (la dirección del listado
 * con sus filtros y su página); cualquier otra cosa vuelve al listado, así `?volver=` nunca sirve de
 * redirección abierta.
 */
export const LISTADO_SORTEOS = "/administracion/concursos/";
/** 16/12/2026: "← Simulación" desde el detalle de un sorteo abierto en la tabla de premios. */
export const SIMULACION = "/simulacion/";

export function rutaVolver(
  valor: string | null | undefined,
  porDefecto = LISTADO_SORTEOS,
  prefijo = LISTADO_SORTEOS,
): string {
  const texto = (valor ?? "").trim();
  const sinConsulta = texto.split("?", 1)[0] ?? "";
  if (
    !texto.startsWith(prefijo) ||
    texto.includes("//") ||
    texto.includes("\\") ||
    sinConsulta.includes("..") ||
    [...texto].some((c) => c.charCodeAt(0) < 32 || c.charCodeAt(0) === 127)
  ) {
    return porDefecto;
  }
  return texto;
}

/**
 * 16/12/2026: el `?volver=` del detalle de un sorteo abierto desde la Simulación, como
 * `quini6.navegacion.volver_a_simulacion`: la dirección (con `rutaVolver`) y su combinación, en el
 * orden ingresado, solo si es una consulta válida (seis números distintos de 00 a 45 y, si están,
 * fechas válidas con `desde` ≤ `hasta`, como `dominio.simulacion.leer_consulta`); si no, `null`.
 * No decide nada más: el detalle solo muestra y pinta esos números.
 */
export function volverASimulacion(
  valor: string | null | undefined,
): { ruta: string; numeros: number[] } | null {
  const ruta = rutaVolver(valor, "", SIMULACION);
  if (!ruta) return null;
  const consulta = new URLSearchParams(ruta.split("?", 2)[1] ?? "");
  const numeros: number[] = [];
  for (const campo of ["n1", "n2", "n3", "n4", "n5", "n6"]) {
    const texto = (consulta.get(campo) ?? "").trim();
    const n = Number(texto);
    if (!/^\d{1,2}$/.test(texto) || n > 45 || numeros.includes(n)) return null;
    numeros.push(n);
  }
  const [desde, hasta] = [consulta.get("desde") ?? "", consulta.get("hasta") ?? ""];
  if ((desde.trim() && !aIso(desde)) || (hasta.trim() && !aIso(hasta))) return null;
  if (aIso(desde) && aIso(hasta) && aIso(desde) > aIso(hasta)) return null;
  return { ruta, numeros };
}
