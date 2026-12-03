// [005] RN-04, T032: BarraResultados con el marcado de templates/ui/_barra_resultados.html.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { BarraResultados } from "./barra-resultados";

afterEach(cleanup);

describe("BarraResultados", () => {
  it("sin filtros: solo el total, anunciado", () => {
    render(<BarraResultados rango="Sorteos 1 a 12 de 12" />);
    expect(screen.getByRole("status").textContent).toBe("Sorteos 1 a 12 de 12");
    expect(screen.queryByRole("list")).toBeNull();
  });

  it("con filtros: lista con nombre, Quitar filtros y la acción masiva", () => {
    render(
      <BarraResultados
        rango="Sorteos 1 a 12 de 12"
        aplicados={[{ texto: "Año: 2026", quitar: "?revision=listo" }]}
        quitarTodos="/administracion/concursos/"
      >
        <button type="submit">Publicar los 12 sorteos filtrados</button>
      </BarraResultados>,
    );
    expect(screen.getByRole("list", { name: msg("filtro.lista") })).toBeTruthy();
    expect(screen.getByRole("link", { name: msg("listado.quitar") }).getAttribute("href")).toBe(
      "/administracion/concursos/",
    );
    expect(screen.getByRole("button", { name: "Publicar los 12 sorteos filtrados" })).toBeTruthy();
  });
});
