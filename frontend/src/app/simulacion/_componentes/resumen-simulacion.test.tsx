// [006] T025, HU-01 (ui/patrones.md § 5.6): el resumen con ListaDatos, bolillas con texto accesible
// y plurales del catálogo.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { ResumenSimulacion } from "./resumen-simulacion";

afterEach(cleanup);

const RESUMEN = {
  periodo_desde: "2025-02-01",
  periodo_hasta: "2025-02-28",
  sorteos_considerados: 1312,
  total_premios: 3,
  premios_por_modalidad: [
    { modalidad: "PRIMER_SORTEO", modalidad_nombre: "TRADICIONAL", cantidad: 2 },
    { modalidad: "REVANCHA", modalidad_nombre: "REVANCHA", cantidad: 1 },
  ],
  pendientes_determinacion: 0,
};

/** El `dd` de un dato por su rótulo. */
function valor(rotulo: string) {
  return screen.getByText(rotulo, { selector: "dt" }).nextElementSibling as HTMLElement;
}

describe("ResumenSimulacion", () => {
  it("h2 Resumen y un ListaDatos con combinación, período, sorteos y premios", () => {
    const { container } = render(
      <ResumenSimulacion combinacion={[3, 7, 11, 15, 28, 42]} resumen={RESUMEN} />,
    );
    expect(screen.getByRole("heading", { level: 2, name: msg("sim.resumen") })).toBeTruthy();
    expect(container.querySelectorAll("[data-lista-datos]")).toHaveLength(1);
    expect(Array.from(container.querySelectorAll("dt"), (d) => d.textContent)).toEqual([
      msg("sim.dato_combinacion"),
      msg("sim.dato_periodo"),
      msg("sim.dato_sorteos"),
      msg("sim.dato_premios"),
    ]);
    expect(valor(msg("sim.dato_periodo")).textContent).toBe(
      msg("sim.periodo_del_al", { desde: "01/02/2025", hasta: "28/02/2025" }),
    );
    expect(valor(msg("sim.dato_sorteos")).textContent).toBe("1.312");
  });

  it("las bolillas son decorativas y el texto accesible es la lista '03, 07, …'", () => {
    render(<ResumenSimulacion combinacion={[3, 7, 11, 15, 28, 42]} resumen={RESUMEN} />);
    const dd = valor(msg("sim.dato_combinacion"));
    const lista = dd.querySelector("ul")!;
    expect(lista.getAttribute("aria-hidden")).toBe("true");
    expect(Array.from(lista.querySelectorAll("li.bolilla"), (li) => li.textContent)).toEqual([
      "03",
      "07",
      "11",
      "15",
      "28",
      "42",
    ]);
    expect(dd.querySelector(".visualmente-oculto")?.textContent).toBe("03, 07, 11, 15, 28, 42");
  });

  it("premios: el total primero y una línea por modalidad, sin traducir", () => {
    render(<ResumenSimulacion combinacion={[3, 7, 11, 15, 28, 42]} resumen={RESUMEN} />);
    const dd = valor(msg("sim.dato_premios"));
    // El total va separado de las líneas también en el texto (lectores, guion E2E).
    expect(dd.textContent).toMatch(/^3\s/);
    const lineas = within(dd).getAllByRole("listitem");
    expect(lineas.map((li) => li.textContent)).toEqual([
      msg("sim.premios_modalidad", { modalidad: "TRADICIONAL", n: 2 }),
      msg("sim.premios_modalidad", { modalidad: "REVANCHA", n: 1 }),
    ]);
    expect(lineas.every((li) => li.getAttribute("translate") === "no")).toBe(true);
  });

  it("sin sorteos ni período pedido: sin 'Período', con 0 sorteos y 0 premios, sin líneas", () => {
    render(
      <ResumenSimulacion
        combinacion={[3, 7, 11, 15, 28, 42]}
        resumen={{
          ...RESUMEN,
          periodo_desde: null,
          periodo_hasta: null,
          sorteos_considerados: 0,
          total_premios: 0,
          premios_por_modalidad: [],
        }}
      />,
    );
    expect(screen.queryByText(msg("sim.dato_periodo"), { selector: "dt" })).toBeNull();
    expect(valor(msg("sim.dato_sorteos")).textContent).toBe("0");
    const premios = valor(msg("sim.dato_premios"));
    expect(premios.textContent).toBe("0");
    expect(premios.querySelector("ul")).toBeNull();
  });

  it("sin pendientes no hay línea; con pendientes, al pie, con plural y separador de miles", () => {
    const { container, rerender } = render(
      <ResumenSimulacion combinacion={[3, 7, 11, 15, 28, 42]} resumen={RESUMEN} />,
    );
    expect(container.querySelector("[data-pendientes-determinacion]")).toBeNull();
    rerender(
      <ResumenSimulacion
        combinacion={[3, 7, 11, 15, 28, 42]}
        resumen={{ ...RESUMEN, pendientes_determinacion: 1 }}
      />,
    );
    const linea = container.querySelector("[data-pendientes-determinacion]")!;
    expect(linea.textContent).toBe(msg("sim.pendientes_uno"));
    // RN-13: texto común al pie del resumen, sin insignia ni rol de alerta.
    expect(linea.previousElementSibling?.matches("[data-lista-datos]")).toBe(true);
    expect(linea.querySelector("[data-insignia]")).toBeNull();
    expect(linea.getAttribute("role")).toBeNull();
    rerender(
      <ResumenSimulacion
        combinacion={[3, 7, 11, 15, 28, 42]}
        resumen={{ ...RESUMEN, pendientes_determinacion: 1500 }}
      />,
    );
    expect(container.querySelector("[data-pendientes-determinacion]")?.textContent).toBe(
      msg("sim.pendientes", { n: "1.500" }),
    );
  });
});
