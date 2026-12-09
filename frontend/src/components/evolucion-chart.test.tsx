// Rediseño de Estadísticas (08/12/2026): el mismo cálculo que estadisticas/graficos.py ::
// calcular_evolucion (valores obtenidos de Django con los mismos datos) y el mismo marcado accesible.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { millones as enMillones } from "@/lib/formato";

import {
  calcularEvolucion,
  EvolucionChart,
  pasoRedondo,
  textoTendencia,
  type SerieDestinado,
} from "./evolucion-chart";

afterEach(cleanup);

const tradicional: SerieDestinado = {
  modalidad: "PRIMER_SORTEO",
  modalidad_nombre: "TRADICIONAL",
  slug: "primer-sorteo",
  puntos: [
    { sorteo: 1, fecha: "2024-07-03", destinado: "354668162.00" },
    { sorteo: 2, fecha: "2024-07-07", destinado: "459130389.00" },
    { sorteo: 3, fecha: "2024-07-10", destinado: "1119900000.00" },
  ],
  inicio: "354668162.00",
  fin: "1119900000.00",
  variacion: "215.76",
  tendencia: "sube",
};
const pozoExtra: SerieDestinado = {
  modalidad: "PREMIO_EXTRA",
  modalidad_nombre: "POZO EXTRA",
  slug: "premio-extra",
  puntos: [
    { sorteo: 1, fecha: "2024-07-03", destinado: "65000000.00" },
    { sorteo: 3, fecha: "2024-07-10", destinado: "65000000.00" },
  ],
  inicio: "65000000.00",
  fin: "65000000.00",
  variacion: "0.00",
  tendencia: "igual",
};

const NBSP = / /g;

describe("millones", () => {
  it.each([
    ["354668162", 1, "354,7"],
    ["1316822171", 1, "1.316,8"],
    ["1500000000", 0, "1.500"],
    ["250000", 2, "0,25"],
    ["0", 0, "0"],
  ])("%s con %i decimales → %s (como formatear_millones)", (valor, decimales, texto) => {
    expect(enMillones(valor, decimales)).toBe(texto);
  });
});

describe("calcularEvolucion", () => {
  it("pasos redondos como Django", () => {
    expect(pasoRedondo(1_119_900_000)).toBe(500_000_000);
    expect(pasoRedondo(3_500_000_000)).toBe(1_000_000_000);
    expect(pasoRedondo(85_000_000)).toBe(25_000_000);
  });

  it("todas las modalidades: la geometría de Django", () => {
    const g = calcularEvolucion([tradicional, pozoExtra], "PRIMER_SORTEO", "ancho");
    expect(g.cuadricula).toEqual([
      { y: 236, yTexto: 231, texto: "" },
      { y: 164, yTexto: 159, texto: "$ 500 M" },
      { y: 92, yTexto: 87, texto: "$ 1.000 M" },
      { y: 20, yTexto: 15, texto: "$ 1.500 M" },
    ]);
    expect(g.marcasX).toEqual([
      { x: 4, texto: "03/07", anclaje: "start" },
      { x: 410.9, texto: "07/07", anclaje: "middle" },
      { x: 716, texto: "10/07", anclaje: "end" },
    ]);
    // La consultada se dibuja última; con varias líneas no hay área.
    expect(g.series.map((s) => [s.slug, s.puntos, s.area, s.consultada])).toEqual([
      ["premio-extra", "4,226.6 716,226.6", null, false],
      ["primer-sorteo", "4,184.9 410.9,169.9 716,74.7", null, true],
    ]);
  });

  it("una sola modalidad, angosto: área y título de cada punto", () => {
    const g = calcularEvolucion([tradicional], "PRIMER_SORTEO", "angosto");
    expect(g.cuadricula.map((c) => c.y)).toEqual([214, 150, 86, 22]);
    expect(g.series[0]?.area).toBe("M4,214 L4,168.6 L205.1,155.2 L356,70.7 L356,214 Z");
    expect(g.series[0]?.circulos[0]?.titulo.replace(NBSP, " ")).toBe(
      "TRADICIONAL, N.º 1 (03/07/2024): $ 354,7 M",
    );
  });

  it("textos de tendencia", () => {
    expect(textoTendencia(tradicional)).toBe("Subió 215,76 %");
    expect(textoTendencia(pozoExtra)).toBe("Sin cambios");
    expect(textoTendencia({ ...tradicional, variacion: "-12.5", tendencia: "baja" })).toBe(
      "Bajó 12,50 %",
    );
    expect(textoTendencia({ ...tradicional, variacion: null })).toBe("Subió");
  });
});

describe("EvolucionChart", () => {
  it("dos tamaños con nombre accesible, 'Mostrar' con enlaces y la lista en texto", () => {
    render(
      <EvolucionChart
        series={[tradicional, pozoExtra]}
        modalidad="PRIMER_SORTEO"
        modalidadNombre="TRADICIONAL"
        todas
        hrefModalidad="?modalidad=PRIMER_SORTEO"
        hrefTodas="?modalidad=PRIMER_SORTEO&evolucion=todas"
        desde="2024-07-03"
        hasta="2024-07-10"
      />,
    );
    const graficos = screen.getAllByRole("img");
    expect(graficos).toHaveLength(2);
    expect(graficos[0]?.getAttribute("aria-labelledby")).toBe(
      "evolucion-titulo-ancho evolucion-desc-ancho",
    );
    expect(graficos[0]?.querySelector("title")?.textContent).toBe(
      "Monto destinado a premios en cada sorteo: TRADICIONAL, POZO EXTRA",
    );
    expect(
      screen.getByRole("link", { name: "Todas las modalidades" }).getAttribute("aria-current"),
    ).toBe("true");
    expect(screen.getByRole("link", { name: "TRADICIONAL" }).getAttribute("href")).toBe(
      "?modalidad=PRIMER_SORTEO#titulo-evolucion",
    );
    const lista = screen.getByRole("list", { name: "Primer y último sorteo del período" });
    expect(lista.querySelector('[aria-current="true"]')?.textContent).toContain("TRADICIONAL");
    expect(lista.textContent).toContain("De $ 354,7 M a $ 1.119,9 M");
  });
});
