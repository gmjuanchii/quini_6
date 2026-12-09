// [003] T184, CHK022: el mismo cálculo que estadisticas/views.py :: _grafico (valores obtenidos de
// Django con los mismos datos) y el mismo marcado accesible.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { calcularGrafico, FrequencyChart } from "./frequency-chart";

afterEach(cleanup);

const href = (n: number) =>
  `?modalidad=PRIMER_SORTEO&numero=${String(n).padStart(2, "0")}#frecuencias`;

const porTres = Array.from({ length: 46 }, (_, n) => ({ numero: n, frecuencia: (n * 7) % 3 }));

describe("calcularGrafico", () => {
  it("dimensiones y barras como Django", () => {
    const g = calcularGrafico(porTres, 7);
    expect([g.ancho, g.alto, g.base, g.yTexto]).toEqual([460, 166, 150, 162]);
    expect(g.barras[0]).toEqual({
      numero: 0,
      frecuencia: 0,
      x: 1,
      xTexto: 5,
      xMarca: 0,
      y: 150,
      alto: 0,
      ancho: 8,
      consultado: false,
    });
    expect(g.barras[1]).toMatchObject({ x: 11, y: 75, alto: 75 });
    expect(g.barras[2]).toMatchObject({ y: 0, alto: 150 });
    expect(g.barras[7]).toMatchObject({ consultado: true, y: 75 });
  });

  it("alto proporcional al máximo", () => {
    const numeros = Array.from({ length: 46 }, (_, n) => ({
      numero: n,
      frecuencia: [1, 2, 3][n % 3]!,
    }));
    expect(
      calcularGrafico(numeros, null)
        .barras.slice(0, 3)
        .map((b) => [b.alto, b.y]),
    ).toEqual([
      [50, 100],
      [100, 50],
      [150, 0],
    ]);
  });

  it("sin apariciones no divide por cero", () => {
    const ceros = Array.from({ length: 46 }, (_, n) => ({ numero: n, frecuencia: 0 }));
    expect(calcularGrafico(ceros, null).barras.every((b) => b.alto === 0)).toBe(true);
  });
});

describe("FrequencyChart", () => {
  it("role=img con título, descripción y el consultado resaltado", () => {
    render(
      <FrequencyChart
        numeros={porTres}
        consultado={7}
        modalidad="Tradicional – Primer Sorteo"
        cantidadSorteos={3}
        hrefNumero={href}
      />,
    );
    // [005] T121: dos orientaciones; la vertical es la primera.
    const grafico = screen.getAllByRole("img")[0]!;
    expect(grafico.getAttribute("aria-labelledby")).toBe("grafico-titulo grafico-descripcion");
    expect(document.getElementById("grafico-titulo")!.textContent).toBe(
      "Frecuencia de cada número en Tradicional – Primer Sorteo",
    );
    expect(document.getElementById("grafico-descripcion")!.textContent).toBe(
      "Gráfico de barras con las apariciones de cada número de 00 a 45 en 3 sorteos considerados; el 07 aparece resaltado.",
    );
    expect(grafico.querySelectorAll("rect.barra")).toHaveLength(46);
    expect(grafico.querySelector("rect.barra--consultada")!.getAttribute("x")).toBe("71");
  });

  it("09/12/2026: cada barra es un enlace que consulta su número", () => {
    render(
      <FrequencyChart
        numeros={porTres}
        consultado={null}
        modalidad="Tradicional"
        cantidadSorteos={3}
        hrefNumero={href}
      />,
    );
    // jsdom no da rol de enlace a los <a> de SVG: se verifica el marcado.
    const enlaces = document.querySelectorAll("svg a.barra-enlace");
    expect(enlaces).toHaveLength(92); // 46 por orientación
    const siete = enlaces[7]!;
    expect(siete.getAttribute("href")).toBe("?modalidad=PRIMER_SORTEO&numero=07#frecuencias");
    expect(siete.querySelector("title")!.textContent).toBe("Consultar el 07: 1 aparición");
  });
});

// [005] AC-7.5, R-15, T121: la misma información en dos orientaciones.
describe("FrequencyChart en dos orientaciones", () => {
  it("verticales desde 768 px y horizontales por debajo, cada una con su role=img", () => {
    const { container } = render(
      <FrequencyChart
        numeros={porTres}
        consultado={7}
        modalidad="Tradicional"
        cantidadSorteos={3}
        hrefNumero={href}
      />,
    );
    const vertical = container.querySelector('svg[data-orientacion="vertical"]')!;
    const horizontal = container.querySelector('svg[data-orientacion="horizontal"]')!;
    expect(vertical.getAttribute("class")).toContain("hidden");
    expect(vertical.getAttribute("class")).toContain("md:block");
    expect(horizontal.getAttribute("class")).toContain("md:hidden");
    expect(vertical.getAttribute("role")).toBe("img");
    expect(horizontal.getAttribute("role")).toBe("img");
    expect(horizontal.getAttribute("viewBox")).toMatch(/^0 0 360 /);
    const rotulos = Array.from(horizontal.querySelectorAll("text"));
    expect(rotulos.length).toBeGreaterThanOrEqual(46);
    expect(rotulos.every((r) => Number(r.getAttribute("font-size")) >= 12)).toBe(true);
    // El número consultado resaltado en las dos.
    expect(vertical.querySelectorAll(".barra--consultada")).toHaveLength(1);
    expect(horizontal.querySelectorAll(".barra--consultada")).toHaveLength(1);
  });

  it("largo horizontal proporcional al máximo", () => {
    const g = calcularGrafico(porTres, null);
    expect(g.filas[2]!.largo).toBe(286);
    expect(g.filas[1]!.largo).toBe(143);
    expect(g.filas[0]!.largo).toBe(0);
    expect(g.altoHorizontal).toBe(46 * 18 + 2);
  });
});
