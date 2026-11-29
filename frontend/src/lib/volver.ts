/**
 * "Volver a sorteos" ([004] R-21, AC-6.7): la misma regla que `quini6.navegacion.ruta_volver`.
 * Solo se acepta una ruta relativa propia bajo `/administracion/concursos/` (la dirección del listado
 * con sus filtros y su página); cualquier otra cosa vuelve al listado, así `?volver=` nunca sirve de
 * redirección abierta.
 */
export const LISTADO_SORTEOS = "/administracion/concursos/";

export function rutaVolver(valor: string | null | undefined, porDefecto = LISTADO_SORTEOS): string {
  const texto = (valor ?? "").trim();
  const sinConsulta = texto.split("?", 1)[0] ?? "";
  if (
    !texto.startsWith(LISTADO_SORTEOS) ||
    texto.includes("//") ||
    texto.includes("\\") ||
    sinConsulta.includes("..") ||
    [...texto].some((c) => c.charCodeAt(0) < 32 || c.charCodeAt(0) === 127)
  ) {
    return porDefecto;
  }
  return texto;
}
