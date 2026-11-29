// [004] FR-031, FR-032, AC-6.2 a AC-6.11 (T146): FiltrosSorteos, mismo marcado que
// templates/ui/_filtros_sorteos.html (tests/unit/test_componentes_listado.py).
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { FiltrosSorteos, type DatosFiltros } from "./filtros-sorteos";

afterEach(cleanup);

const BASE: DatosFiltros = {
  accion: "/administracion/concursos/",
  valores: {},
  errores: {},
  aplicados: 0,
  resumen: "",
  anios: [2024, 2023],
  estados: [{ valor: "completo", texto: "Completo" }],
  revisiones: [{ valor: "con_errores", texto: "Con errores bloqueantes" }],
};

describe("FiltrosSorteos", () => {
  it("plegado sin filtros, con búsqueda con nombre y todos los campos", () => {
    const { container } = render(<FiltrosSorteos datos={BASE} />);
    const detalles = container.querySelector("details[data-filtros-sorteos]")!;
    expect(detalles.hasAttribute("open")).toBe(false);
    expect(detalles.querySelector("summary")?.textContent).toBe(msg("listado.filtros"));
    const formulario = screen.getByRole("search", { name: msg("listado.filtrar_aria") });
    expect(formulario.getAttribute("method")).toBe("get");
    for (const clave of [
      "listado.anio",
      "listado.numero_desde",
      "listado.numero_hasta",
      "listado.fecha_desde",
      "listado.fecha_hasta",
      "listado.estado",
      "listado.revision",
    ] as const) {
      expect(screen.getByLabelText(msg(clave))).toBeTruthy();
    }
    expect(container.querySelectorAll('input[inputmode="numeric"]')).toHaveLength(2);
    expect(screen.getByRole("button", { name: msg("listado.aplicar") })).toBeTruthy();
    const quitar = screen.getByRole("link", { name: msg("listado.quitar") });
    expect(quitar.getAttribute("href")).toBe("/administracion/concursos/");
  });

  it("abierto con filtros aplicados, con la cantidad y el resumen", () => {
    const { container } = render(
      <FiltrosSorteos
        datos={{
          ...BASE,
          valores: { anio: "2024", revision: "con_errores" },
          aplicados: 2,
          resumen: "Filtros: año 2024 · revisión: con errores bloqueantes",
        }}
      />,
    );
    expect(container.querySelector("details")!.hasAttribute("open")).toBe(true);
    expect(container.textContent).toContain(msg("listado.filtros_aplicados", { n: 2 }));
    expect(container.textContent).toContain(
      "Filtros: año 2024 · revisión: con errores bloqueantes",
    );
    expect((screen.getByLabelText(msg("listado.anio")) as HTMLSelectElement).value).toBe("2024");
  });

  it("errores junto al campo con aria-invalid y aria-describedby", () => {
    const texto = msg("listado.numero_rango");
    const { container } = render(
      <FiltrosSorteos
        datos={{ ...BASE, valores: { numero_desde: "9" }, errores: { numero_desde: texto } }}
      />,
    );
    expect(container.querySelector("details")!.hasAttribute("open")).toBe(true);
    const campo = screen.getByLabelText(msg("listado.numero_desde"));
    expect(campo.getAttribute("aria-invalid")).toBe("true");
    expect(campo.getAttribute("aria-describedby")).toBe("filtro-numero_desde_error");
    expect(container.querySelector("#filtro-numero_desde_error")?.textContent).toBe(texto);
  });
});
