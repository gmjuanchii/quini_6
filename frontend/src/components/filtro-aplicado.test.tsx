// [005] RN-04, FR-007, T032: el nombre accesible empieza con el texto visible; la x es decorativa.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { FiltroAplicado } from "./filtro-aplicado";

afterEach(cleanup);

describe("FiltroAplicado", () => {
  it("enlace llamado 'Año: 2026, quitar filtro' con el icono oculto", () => {
    render(<FiltroAplicado filtro={{ texto: "Año: 2026", quitar: "?revision=listo" }} />);
    const enlace = screen.getByRole("link", { name: "Año: 2026, quitar filtro" });
    expect(enlace.getAttribute("href")).toBe("?revision=listo");
    expect(enlace.textContent).toBe("Año: 2026");
    expect(enlace.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
  });
});
