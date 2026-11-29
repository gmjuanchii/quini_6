// [004] FR-005, AC-3.5, contracts/componentes.md § 1: RutaNavegacion con el mismo marcado que
// templates/ui/_ruta_navegacion.html (T010, misma verificación que tests/unit/test_ruta_navegacion.py).
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { RutaNavegacion } from "./ruta-navegacion";

afterEach(cleanup);

const niveles = [
  { texto: msg("adm.titulo"), href: "/administracion/" },
  { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
  { texto: msg("carga.titulo") },
];

describe("RutaNavegacion", () => {
  it("nav con nombre accesible, lista y un elemento por nivel", () => {
    render(<RutaNavegacion niveles={niveles} />);
    const nav = screen.getByRole("navigation", { name: msg("nav.ruta") });
    const lista = within(nav).getByRole("list");
    expect(within(lista).getAllByRole("listitem")).toHaveLength(3);
  });

  it("anteriores como enlaces y el último como página actual", () => {
    const { container } = render(<RutaNavegacion niveles={niveles} />);
    expect(screen.getByRole("link", { name: "Administración" }).getAttribute("href")).toBe(
      "/administracion/",
    );
    expect(screen.getAllByRole("link")).toHaveLength(2);
    const actual = container.querySelector('[aria-current="page"]');
    expect(actual?.tagName).toBe("SPAN");
    expect(actual?.textContent).toBe("Cargar sorteo");
  });

  it("separadores ocultos al lector", () => {
    const { container } = render(<RutaNavegacion niveles={niveles} />);
    const separadores = [...container.querySelectorAll('span[aria-hidden="true"]')];
    expect(separadores.map((s) => s.textContent)).toEqual(["›", "›"]);
  });

  it("un solo nivel, sin enlaces ni separadores", () => {
    const { container } = render(<RutaNavegacion niveles={[{ texto: msg("adm.titulo") }]} />);
    expect(screen.queryAllByRole("link")).toHaveLength(0);
    expect(container.textContent).not.toContain("›");
  });

  it("valores escapados y se parte en varias líneas", () => {
    const { container } = render(<RutaNavegacion niveles={[{ texto: "<b>x</b>" }]} />);
    expect(container.querySelector("b")).toBeNull();
    expect(container.querySelector("ol")?.className).toContain("flex-wrap");
  });
});
