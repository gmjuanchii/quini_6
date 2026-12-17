// [006] T048, R-08 (HU-05): noindex solo con consulta y los parámetros que conservan los enlaces de
// página, los mismos que dan simulaciones/views.py (hay_consulta) y quini6.tablas.parametros_de.
import { describe, expect, it } from "vitest";

import { hayConsulta, parametrosDeConsulta } from "./consulta";

describe("hayConsulta", () => {
  it("con alguno de n1…n6 en la dirección, aunque esté vacío o tenga errores", () => {
    expect(hayConsulta({ n1: "03", n2: "07" })).toBe(true);
    expect(hayConsulta({ n4: "" })).toBe(true);
    expect(hayConsulta({ n6: ["99", "1"] })).toBe(true);
  });

  it("sin n1…n6 no hay consulta, aunque haya período o página (AC-1.10)", () => {
    expect(hayConsulta({})).toBe(false);
    expect(hayConsulta({ desde: "2025-01-01", pagina: "2", n7: "1" })).toBe(false);
  });
});

describe("parametrosDeConsulta", () => {
  it("n1…n6 en el orden ingresado y en dos dígitos, y el período en AAAA-MM-DD", () => {
    const consulta = {
      numeros: [42, 7, 15, 3, 28, 11],
      combinacion: [3, 7, 11, 15, 28, 42],
      desde: "2020-01-01",
      hasta: "2025-12-31",
    };
    expect(parametrosDeConsulta(consulta)).toEqual({
      n1: "42",
      n2: "07",
      n3: "15",
      n4: "03",
      n5: "28",
      n6: "11",
      desde: "2020-01-01",
      hasta: "2025-12-31",
    });
  });

  it("sin las fechas que no se pidieron", () => {
    const p = parametrosDeConsulta({
      numeros: [0, 1, 2, 3, 4, 5],
      combinacion: [0, 1, 2, 3, 4, 5],
      desde: null,
      hasta: null,
    });
    expect(p.desde).toBeUndefined();
    expect(p.hasta).toBeUndefined();
  });
});
