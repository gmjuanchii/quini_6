// [005] RN-06, R-14, T057: tipo de columna en DataTable (alineación de encabezado y dato).
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { DataTable } from "./data-table";

afterEach(cleanup);

describe("DataTable con tipos de columna", () => {
  it("cifra alinea a la derecha encabezado y dato; número y fecha a la izquierda con cifras", () => {
    const { container } = render(
      <DataTable
        titulo="Premios"
        encabezados={[
          { id: "sorteo", texto: "Sorteo", tipo: "numero" },
          { id: "fecha", texto: "Fecha", tipo: "fecha" },
          { id: "importe", texto: "Importe", tipo: "cifra" },
        ]}
        filas={[
          {
            clave: "1",
            celdas: { sorteo: "N.º 3319", fecha: "28/11/2026", importe: "$ 1.500,50" },
          },
        ]}
      />,
    );
    const [sorteo, fecha, importe] = Array.from(container.querySelectorAll("thead th"));
    expect(importe?.className).toContain("a-la-derecha");
    expect(sorteo?.className).not.toContain("a-la-derecha");
    const celdas = Array.from(container.querySelectorAll("tbody td"));
    expect(celdas.map((c) => c.getAttribute("data-tipo"))).toEqual(["numero", "fecha", "cifra"]);
    expect(celdas[0]?.className).toContain("cifras");
    expect(celdas[2]?.className).toContain("a-la-derecha");
    expect(fecha?.className).toContain("text-left");
  });

  it('alineacion "derecha" de [003] equivale a cifra', () => {
    const { container } = render(
      <DataTable
        titulo="Frecuencias"
        encabezados={[{ id: "frecuencia", texto: "Apariciones", alineacion: "derecha" }]}
        filas={[{ clave: "1", celdas: { frecuencia: "12" } }]}
      />,
    );
    expect(container.querySelector("td")?.getAttribute("data-tipo")).toBe("cifra");
  });
});
