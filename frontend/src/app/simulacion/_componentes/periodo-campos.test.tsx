// [006] T043, T039 (ui/patrones.md § 5.6): "Período (opcional)" con dos <input type="date"> y el error
// de cada fecha junto a su campo (AC-3.4, AC-3.5, AC-4.1, AC-4.2).
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { PeriodoCampos, valorDeFecha } from "./periodo-campos";

afterEach(cleanup);

describe("valorDeFecha", () => {
  it("con un 422, una fecha válida escrita como dd/mm/aaaa llega al campo como AAAA-MM-DD (RN-08, AC-3.6)", () => {
    expect(
      valorDeFecha({ nombre: "desde", consulta: null, direccion: "01/01/2020", conErrores: true }),
    ).toBe("2020-01-01");
    expect(
      valorDeFecha({ nombre: "hasta", consulta: null, direccion: "2021-12-31", conErrores: true }),
    ).toBe("2021-12-31");
    // Lo que no es una fecha válida queda tal cual (el error lo dice el servidor).
    expect(
      valorDeFecha({ nombre: "desde", consulta: null, direccion: "31/02/2020", conErrores: true }),
    ).toBe("31/02/2020");
    expect(
      valorDeFecha({ nombre: "desde", consulta: null, direccion: undefined, conErrores: true }),
    ).toBe("");
  });

  it("sin consulta (sin n1…n6), vacía aunque la dirección traiga la fecha, como Django (AC-1.10)", () => {
    expect(
      valorDeFecha({ nombre: "desde", consulta: null, direccion: "2020-01-01", conErrores: false }),
    ).toBe("");
  });

  it("con una consulta válida, la fecha de la API", () => {
    const consulta = { desde: "2025-02-01", hasta: null };
    expect(
      valorDeFecha({ nombre: "desde", consulta, direccion: "01/02/2025", conErrores: false }),
    ).toBe("2025-02-01");
    expect(valorDeFecha({ nombre: "hasta", consulta, direccion: "", conErrores: false })).toBe("");
  });

  it("el campo muestra la fecha normalizada (el <input type=date> descarta dd/mm/aaaa)", () => {
    const valor = (direccion: string) =>
      valorDeFecha({ nombre: "desde", consulta: null, direccion, conErrores: true });
    render(
      <PeriodoCampos
        desde={{ nombre: "desde", valor: valor("01/01/2020") }}
        hasta={{ nombre: "hasta", valor: "" }}
      />,
    );
    expect((screen.getByLabelText(msg("listado.fecha_desde")) as HTMLInputElement).value).toBe(
      "2020-01-01",
    );
  });
});

describe("PeriodoCampos", () => {
  it('fieldset "Período (opcional)" con su ayuda y "Fecha desde"/"Fecha hasta" de tipo date', () => {
    render(
      <PeriodoCampos
        desde={{ nombre: "desde", valor: "2020-01-01" }}
        hasta={{ nombre: "hasta", valor: "" }}
      />,
    );
    const grupo = screen.getByRole("group", { name: msg("sim.periodo") });
    expect(grupo.getAttribute("aria-describedby")).toBe("sim-periodo-ayuda");
    expect(screen.getByText(msg("sim.ayuda_periodo")).id).toBe("sim-periodo-ayuda");
    const desde = screen.getByLabelText(msg("listado.fecha_desde")) as HTMLInputElement;
    const hasta = screen.getByLabelText(msg("listado.fecha_hasta")) as HTMLInputElement;
    expect([desde.type, desde.name, desde.value]).toEqual(["date", "desde", "2020-01-01"]);
    expect([hasta.type, hasta.name, hasta.value]).toEqual(["date", "hasta", ""]);
    expect(grupo.querySelector("[aria-invalid]")).toBeNull();
  });

  it("el error de una fecha va junto a su campo, con aria-invalid y aria-describedby (AC-3.4)", () => {
    render(
      <PeriodoCampos
        desde={{ nombre: "desde", valor: "2022-01-01" }}
        hasta={{ nombre: "hasta", valor: "2021-12-31", error: msg("sim.periodo_invertido") }}
      />,
    );
    const hasta = screen.getByLabelText(msg("listado.fecha_hasta"));
    expect(hasta.getAttribute("aria-invalid")).toBe("true");
    const error = document.getElementById(hasta.getAttribute("aria-describedby") ?? "");
    expect(error?.textContent).toBe(msg("sim.periodo_invertido"));
    expect(error?.querySelector("svg[aria-hidden='true']")).not.toBeNull();
    expect(hasta.closest("[data-campo='hasta']")?.contains(error!)).toBe(true);
    expect(
      screen.getByLabelText(msg("listado.fecha_desde")).getAttribute("aria-invalid"),
    ).toBeNull();
  });
});
