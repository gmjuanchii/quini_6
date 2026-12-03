// [005] RN-03, R-06, T054: Filtros generalizado (mismo marcado que templates/ui/_filtros.html).
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { Filtros, type DatosFiltrosGenericos } from "./filtros";

afterEach(cleanup);

const datos = (cambios: Partial<DatosFiltrosGenericos> = {}): DatosFiltrosGenericos => ({
  accion: "/administracion/concursos/",
  aplicados: 2,
  abierto: false,
  grupos: [
    {
      leyenda: msg("filtros.grupo_sorteo"),
      campos: [
        {
          nombre: "anio",
          etiqueta: msg("listado.anio"),
          tipo: "select",
          opciones: [{ valor: "2026", texto: "2026" }],
          valor: "2026",
        },
        { nombre: "numero_desde", etiqueta: msg("listado.numero_desde"), tipo: "numero" },
      ],
    },
    {
      leyenda: msg("filtros.grupo_situacion"),
      campos: [{ nombre: "estado", etiqueta: msg("listado.estado"), tipo: "select", opciones: [] }],
    },
  ],
  ...cambios,
});

describe("Filtros", () => {
  it("plegado con 'Filtros (n)', grupos con leyenda y Aplicar filtros secundario al pie", () => {
    const { container } = render(<Filtros datos={datos()} />);
    const detalles = container.querySelector("details")!;
    expect(detalles.open).toBe(false);
    expect(detalles.querySelector("summary")?.textContent).toBe(msg("listado.filtros_n", { n: 2 }));
    expect(screen.getByRole("group", { name: msg("filtros.grupo_sorteo") })).toBeTruthy();
    const formulario = screen.getByRole("search", { hidden: true });
    expect(formulario.getAttribute("method")).toBe("get");
    const aplicar = within(formulario).getByRole("button", {
      name: msg("listado.aplicar"),
      hidden: true,
    });
    expect(aplicar.getAttribute("data-variante")).toBe("secundario");
    expect((screen.getByLabelText(msg("listado.anio")) as HTMLSelectElement).value).toBe("2026");
  });

  it("abierto con un error, que se asocia al campo", () => {
    const conError = datos({ abierto: true });
    conError.grupos[0]!.campos[1]!.error = msg("listado.numero_invalido");
    const { container } = render(<Filtros datos={conError} />);
    expect(container.querySelector("details")!.open).toBe(true);
    const campo = screen.getByLabelText(msg("listado.numero_desde"));
    expect(campo.getAttribute("aria-invalid")).toBe("true");
    expect(campo.closest("[data-campo]")!.classList.contains("campo--error")).toBe(true);
    expect(document.getElementById(campo.getAttribute("aria-describedby")!)?.textContent).toBe(
      msg("listado.numero_invalido"),
    );
  });

  // [005] T097: casos que venían de filtros-sorteos.test.tsx (componente retirado).
  it("búsqueda con nombre, GET, valor elegido y parámetros ocultos (el orden)", () => {
    const { container } = render(
      <Filtros
        datos={datos({
          accion: "/administracion/extracciones/",
          nombre: msg("ext.anteriores"),
          ocultos: { orden: "fecha" },
        })}
      />,
    );
    const formulario = screen.getByRole("search", { name: msg("ext.anteriores") });
    expect(formulario.getAttribute("method")).toBe("get");
    expect(formulario.getAttribute("action")).toBe("/administracion/extracciones/");
    expect((screen.getByLabelText(msg("listado.anio")) as HTMLSelectElement).value).toBe("2026");
    expect(
      container.querySelector('input[type="hidden"][name="orden"]')?.getAttribute("value"),
    ).toBe("fecha");
    expect(container.querySelectorAll('input[inputmode="numeric"]')).toHaveLength(1);
  });

  it("la opción vacía de un select puede tener su propio texto", () => {
    render(
      <Filtros
        datos={datos({
          grupos: [
            {
              leyenda: msg("filtros.grupo_situacion"),
              campos: [
                {
                  nombre: "estado",
                  etiqueta: msg("ext.filtro_estado"),
                  tipo: "select",
                  opciones: [],
                  todos: msg("ext.filtro_todos"),
                },
              ],
            },
          ],
        })}
      />,
    );
    const select = screen.getByLabelText(msg("ext.filtro_estado")) as HTMLSelectElement;
    expect(select.options.item(0)?.textContent).toBe(msg("ext.filtro_todos"));
  });
});
