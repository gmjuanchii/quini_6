import { describe, expect, it } from "vitest";

import { esSegura, evaluar } from "./contrasena";

// Mismos casos que tests/unit/test_contrasena.py (dominio/contrasena.py).
describe("requisitos de la contraseña nueva", () => {
  it("marca cada requisito por separado", () => {
    expect(evaluar("")).toEqual({
      largo: false,
      mayuscula: false,
      minuscula: false,
      numero: false,
      simbolo: false,
    });
    expect(evaluar("abcdefghij")).toMatchObject({ largo: true, minuscula: true, mayuscula: false });
    expect(evaluar("A1-")).toMatchObject({ mayuscula: true, numero: true, simbolo: true });
  });

  it("cuenta letras acentuadas y la Ñ como mayúsculas o minúsculas", () => {
    expect(evaluar("Ñ")).toMatchObject({ mayuscula: true });
    expect(evaluar("ñá")).toMatchObject({ minuscula: true, mayuscula: false });
  });

  it("mide el largo en caracteres, no en unidades de código", () => {
    expect(evaluar("🎱".repeat(9) + "a").largo).toBe(true);
    expect(evaluar("🎱".repeat(9)).largo).toBe(false);
  });

  it("acepta solo la que cumple todo", () => {
    expect(esSegura("Quini-6-2026")).toBe(true);
    expect(esSegura("Quini 6 2026")).toBe(false); // el espacio no es un símbolo
    expect(esSegura("quini-6-2026")).toBe(false);
    expect(esSegura("Qu-6")).toBe(false);
  });
});
