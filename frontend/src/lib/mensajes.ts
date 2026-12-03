/**
 * Catálogo único de textos visibles ([003] R-13, contracts/mensajes.md).
 *
 * Es el mismo `dominio/mensajes.py` de Django, exportado a `contratos/mensajes.json` con
 * `python manage.py exportar_contratos`. Nunca se escribe un texto visible fuera del catálogo.
 */
import catalogo from "@contratos/mensajes.json";

export type ClaveMensaje = keyof typeof catalogo;

const MENSAJES: Record<string, string> = catalogo;

/** Texto de `clave` con sus variables (`{n}`, `{fecha}`…), como `mensaje()` de Django. */
export function msg(clave: ClaveMensaje, valores?: Record<string, string | number>): string {
  const texto = MENSAJES[clave];
  if (texto === undefined) throw new Error(`Clave de mensaje inexistente: ${clave}`);
  if (!valores) return texto;
  return texto.replace(/\{(\w+)\}/g, (_completo, nombre: string) => {
    if (!(nombre in valores)) throw new Error(`Falta la variable ${nombre} de ${clave}`);
    return String(valores[nombre]);
  });
}

/**
 * [005] R-03, FR-004: texto de una cantidad, en singular si vale 1 (`‹clave›_uno`, si existe) y en
 * plural en cualquier otro caso (0 incluido). La cantidad va como `{n}`, salvo que `valores` traiga
 * otro `n` (por ejemplo, los procesados de `ext.avance`). Igual que `mensaje_cantidad()` de Django.
 */
export function msgCantidad(
  clave: ClaveMensaje,
  cantidad: number,
  valores?: Record<string, string | number>,
): string {
  const singular = `${clave}_uno`;
  const elegida = cantidad === 1 && esClaveMensaje(singular) ? singular : clave;
  return msg(elegida, { n: cantidad, ...valores });
}

export function esClaveMensaje(clave: string): clave is ClaveMensaje {
  return Object.hasOwn(MENSAJES, clave);
}
