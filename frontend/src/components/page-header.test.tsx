// [005] RN-08, R-20, T032: PageHeader con el marcado de templates/ui/_encabezado_pagina.html.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { PageHeader } from "./page-header";

afterEach(cleanup);

const niveles = [
  { texto: msg("adm.titulo"), href: "/administracion/" },
  { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
  { texto: "Sorteo N.º 3319" },
];

describe("PageHeader", () => {
  it("ruta con aria-current en el último nivel, Volver al penúltimo y h1 = último", () => {
    render(<PageHeader niveles={niveles} />);
    const ruta = screen.getByRole("navigation", { name: msg("nav.ruta") });
    expect(within(ruta).getByText("Sorteo N.º 3319").getAttribute("aria-current")).toBe("page");
    const volver = document.querySelector("a[data-volver]")!;
    expect(volver.getAttribute("href")).toBe("/administracion/concursos/");
    expect(volver.textContent).toBe(msg("adm.opcion_sorteos"));
    expect(volver.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Sorteo N.º 3319");
  });

  it("sin ruta conserva Volver; las acciones van en orden", () => {
    render(
      <PageHeader
        niveles={[
          { texto: msg("nav.resultados"), href: "/resultados/" },
          { texto: "Sorteo N.º 1" },
        ]}
        conRuta={false}
        acciones={
          <>
            <a href="/a/">A</a>
            <a href="/b/">B</a>
          </>
        }
      />,
    );
    expect(screen.queryByRole("navigation")).toBeNull();
    expect(document.querySelector("a[data-volver]")?.getAttribute("href")).toBe("/resultados/");
    expect(screen.getAllByRole("link").map((a) => a.textContent)).toEqual([
      msg("nav.resultados"),
      "A",
      "B",
    ]);
  });
});
