// [005] RN-10, R-07, T055: paginación única con números, enlaces comunes y ancla opcional.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { Pagination } from "./pagination";

afterEach(cleanup);

describe("Pagination", () => {
  it("números con la actual señalada, nombre 'Página N' y 'Página N de M'", () => {
    render(<Pagination pagina={5} paginas={12} parametros={{ anio: "2026" }} />);
    const nav = screen.getByRole("navigation", { name: msg("pag.nav") });
    const actual = within(nav).getByRole("link", { name: msg("pag.ir_a", { n: 5 }) });
    expect(actual.getAttribute("aria-current")).toBe("page");
    expect(actual.getAttribute("href")).toBe("?anio=2026&pagina=5");
    expect(
      within(nav).getByText(msg("pag.pagina", { n: 5, m: 12 }).replace(/ /g, " ")),
    ).toBeTruthy();
    const numeros = within(nav)
      .getAllByRole("listitem")
      .map((li) => li.textContent);
    expect(numeros).toEqual(["1", "4", "5", "6", "12"]); // los "…" no se leen
  });

  it("las vecinas se ocultan por debajo de 768 px y los saltos no se leen", () => {
    const { container } = render(<Pagination pagina={5} paginas={12} parametros={{}} />);
    const ocultas = Array.from(container.querySelectorAll("li.max-md\\:hidden")).map(
      (li) => li.textContent,
    );
    expect(ocultas).toEqual(["4", "6"]);
    expect(container.querySelectorAll('li[aria-hidden="true"]')).toHaveLength(2);
  });

  it("enlaces comunes (sin next/link) con el ancla de la sección", () => {
    render(<Pagination pagina={1} paginas={3} parametros={{}} ancla="todos-los-sorteos" />);
    const siguiente = screen.getByRole("link", { name: msg("pag.siguiente") });
    expect(siguiente.getAttribute("href")).toBe("?pagina=2#todos-los-sorteos");
    expect(siguiente.tagName).toBe("A");
    expect(screen.getByRole("link", { name: msg("pag.ir_a", { n: 3 }) }).getAttribute("href")).toBe(
      "?pagina=3#todos-los-sorteos",
    );
  });
});
