// [004] FR-019, AC-2.3: ComparacionValores (T065), mismo marcado que
// templates/ui/_comparacion_valores.html.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { ComparacionValores } from "./comparacion-valores";

afterEach(cleanup);

const FILAS = [
  {
    clave: "UNICO.ganadores",
    rotulo: "Premio Revancha: Ganadores",
    publicado: "1",
    nuevo: "1",
    cambia: false,
  },
  {
    clave: "UNICO.importe_categoria",
    rotulo: "Premio Revancha: Importe destinado a la categoría",
    publicado: "$ 1.450.000.000,00",
    nuevo: "$ 1.500.000.000,00",
    cambia: true,
  },
];

describe("ComparacionValores", () => {
  it("caption y columnas Dato · Publicado vigente · Nuevo", () => {
    const { container } = render(<ComparacionValores filas={FILAS} />);
    expect(container.querySelector("caption")).toBeTruthy();
    const encabezados = screen.getAllByRole("columnheader").map((c) => c.textContent);
    expect(encabezados).toEqual([
      msg("rot.dato"),
      msg("carga.origen_publicado"),
      msg("carga.origen_nuevo"),
    ]);
  });

  it("insignia de texto 'Cambia' solo en las filas que cambian", () => {
    const { container } = render(<ComparacionValores filas={FILAS} />);
    const cambia = container.querySelector('[data-comparacion="UNICO.importe_categoria"]')!;
    const igual = container.querySelector('[data-comparacion="UNICO.ganadores"]')!;
    expect(within(cambia as HTMLElement).getByText(msg("carga.origen_cambia"))).toBeTruthy();
    expect(igual.textContent).not.toContain(msg("carga.origen_cambia"));
    expect(cambia.hasAttribute("data-cambia")).toBe(true);
  });
});
