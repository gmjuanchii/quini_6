/**
 * Requisitos de la contraseña nueva (rediseño de Crear cuenta, 09/12/2026): los mismos de
 * `dominio/contrasena.py` y `static/js/ui.js`. Solo sirven para marcar la lista mientras se escribe
 * y para la validación previa; Django siempre los repite (`RegistroForm`).
 */
import type { ClaveMensaje } from "@/lib/mensajes";

export const LARGO_MINIMO = 10;

export const REQUISITOS = [
  ["largo", "cuenta.requisito_largo"],
  ["mayuscula", "cuenta.requisito_mayuscula"],
  ["minuscula", "cuenta.requisito_minuscula"],
  ["numero", "cuenta.requisito_numero"],
  ["simbolo", "cuenta.requisito_simbolo"],
] as const satisfies readonly (readonly [string, ClaveMensaje])[];

export type Requisito = (typeof REQUISITOS)[number][0];

/** Cada requisito → si `texto` lo cumple (categorías Unicode, largo en caracteres). */
export function evaluar(texto: string): Record<Requisito, boolean> {
  return {
    largo: Array.from(texto).length >= LARGO_MINIMO,
    mayuscula: /\p{Lu}/u.test(texto),
    minuscula: /\p{Ll}/u.test(texto),
    numero: /\p{Nd}/u.test(texto),
    simbolo: /[\p{P}\p{S}]/u.test(texto),
  };
}

export function esSegura(texto: string): boolean {
  return Object.values(evaluar(texto)).every(Boolean);
}
