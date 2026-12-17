"use client";
/**
 * Casilleros de la combinación (mejora progresiva; 16/12/2026, a pedido del responsable): mismo
 * comportamiento que `static/js/simulacion.js` en Django. No dibuja nada; sin scripts, el formulario
 * funciona igual y Django valida todo.
 * - Foco inicial en "Número 1" con la página vacía (`data-foco-inicial` del formulario), solo con un
 *   puntero fino: en el teléfono no se abre el teclado sin que se pida (ui/patrones.md § 5.6).
 * - Al completar un número pasa al casillero siguiente (`completo`); con el casillero vacío, la
 *   tecla de borrar vuelve al anterior.
 */
import { useEffect } from "react";

const NUMEROS = ["n1", "n2", "n3", "n4", "n5", "n6"];

/** Dos cifras, o una de 5 a 9: ningún número de 50 en adelante es válido, no hay otra cifra. */
export function completo(valor: string): boolean {
  return /^\d{2}$/.test(valor) || /^[5-9]$/.test(valor);
}

export function Casilleros() {
  useEffect(() => {
    const form = document.querySelector<HTMLFormElement>("form[data-formulario-simulacion]");
    if (!form) return;
    const casilleros = NUMEROS.map((n) =>
      form.querySelector<HTMLInputElement>(`input[name="${n}"]`),
    );
    const primero = casilleros[0];
    if (
      primero &&
      form.hasAttribute("data-foco-inicial") &&
      window.matchMedia("(pointer: fine)").matches &&
      (!document.activeElement || document.activeElement === document.body)
    ) {
      primero.focus();
    }

    const alEscribir = (evento: Event) => {
      const i = casilleros.indexOf(evento.target as HTMLInputElement);
      const tipo = (evento as InputEvent).inputType;
      const escribe = !tipo || tipo.startsWith("insert"); // no al borrar
      const siguiente = casilleros[i + 1];
      if (i < 0 || !siguiente || !escribe || !completo((evento.target as HTMLInputElement).value)) {
        return;
      }
      siguiente.focus();
      siguiente.select();
    };
    const alTeclear = (evento: KeyboardEvent) => {
      const i = casilleros.indexOf(evento.target as HTMLInputElement);
      const anterior = casilleros[i - 1];
      if (i > 0 && anterior && evento.key === "Backspace" && casilleros[i]?.value === "") {
        evento.preventDefault();
        anterior.focus();
      }
    };
    form.addEventListener("input", alEscribir);
    form.addEventListener("keydown", alTeclear);
    return () => {
      form.removeEventListener("input", alEscribir);
      form.removeEventListener("keydown", alTeclear);
    };
  }, []);

  return null;
}
