// 16/12/2026 (ui/patrones.md § 5.6): foco inicial y avance entre los casilleros, como
// static/js/simulacion.js en Django.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { msg } from "@/lib/mensajes";

import { Casilleros, completo } from "./casilleros";
import { CAMPOS_VACIOS, CombinacionCampos } from "./combinacion-campos";

const casillero = (n: number) =>
  screen.getByLabelText(msg("sim.numero_n", { n })) as HTMLInputElement;

function dibujar({ vacia = true } = {}) {
  render(
    <form data-formulario-simulacion="" data-foco-inicial={vacia ? "" : undefined}>
      <CombinacionCampos campos={CAMPOS_VACIOS} />
      <Casilleros />
    </form>,
  );
}

function escribir(campo: HTMLInputElement, valor: string, inputType = "insertText") {
  campo.focus();
  fireEvent.input(campo, { target: { value: valor }, inputType });
}

function punteroFino(fino: boolean) {
  vi.stubGlobal("matchMedia", (consulta: string) => ({
    matches: fino && consulta === "(pointer: fine)",
  }));
}

beforeEach(() => punteroFino(true));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("completo", () => {
  it("dos cifras, o una de 5 a 9", () => {
    for (const v of ["00", "07", "45", "99", "5", "9"]) expect(completo(v)).toBe(true);
    for (const v of ["", "0", "4", "a", "1a"]) expect(completo(v)).toBe(false);
  });
});

describe("Casilleros", () => {
  it('con la página vacía y puntero fino, el foco va a "Número 1"', () => {
    dibujar();
    expect(document.activeElement).toBe(casillero(1));
  });

  it("con una consulta o en el teléfono, no mueve el foco", () => {
    dibujar({ vacia: false });
    expect(document.activeElement).toBe(document.body);
    cleanup();
    punteroFino(false);
    dibujar();
    expect(document.activeElement).toBe(document.body);
  });

  it("al completar un número pasa al siguiente; con una cifra ambigua, no", () => {
    dibujar();
    escribir(casillero(1), "0");
    expect(document.activeElement).toBe(casillero(1));
    escribir(casillero(1), "03");
    expect(document.activeElement).toBe(casillero(2));
    escribir(casillero(2), "7");
    expect(document.activeElement).toBe(casillero(3));
    escribir(casillero(6), "42");
    expect(document.activeElement).toBe(casillero(6));
  });

  it("al borrar no avanza; borrar en un casillero vacío vuelve al anterior", () => {
    dibujar();
    escribir(casillero(1), "7", "deleteContentBackward");
    expect(document.activeElement).toBe(casillero(1));
    casillero(3).focus();
    fireEvent.keyDown(casillero(3), { key: "Backspace" });
    expect(document.activeElement).toBe(casillero(2));
    escribir(casillero(2), "1");
    fireEvent.keyDown(casillero(2), { key: "Backspace" });
    expect(document.activeElement).toBe(casillero(2));
  });
});
