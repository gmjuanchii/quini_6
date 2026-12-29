// [001] RN-05 (enmienda del 22/12/2026): una o varias modalidades del sorteo elegido.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { modalidadesDe, SelectorModalidades } from "./selector-modalidades";

afterEach(cleanup);

const TR = { slug: "primer-sorteo", nombre: "TRADICIONAL" };
const LS = { slug: "la-segunda", nombre: "LA SEGUNDA" };
const RV = { slug: "revancha", nombre: "REVANCHA" };
const SORTEOS = [
  { numero: 1, modalidades: [TR, RV] },
  { numero: 2, modalidades: [TR, LS, RV] },
];

describe("modalidadesDe", () => {
  it("las del sorteo elegido o, sin elegir, todas en su orden", () => {
    expect(modalidadesDe(SORTEOS, "1")).toEqual([TR, RV]);
    expect(modalidadesDe(SORTEOS, "")).toEqual([TR, LS, RV]);
    expect(modalidadesDe([], "")).toEqual([]);
  });
});

describe("SelectorModalidades", () => {
  it("permite marcar una o varias", () => {
    render(<SelectorModalidades opciones={[TR, LS, RV]} iniciales={["primer-sorteo"]} />);
    fireEvent.click(screen.getByLabelText("LA SEGUNDA"));
    const marcadas = screen
      .getAllByRole<HTMLInputElement>("checkbox")
      .filter((c) => c.checked)
      .map((c) => c.value);
    expect(marcadas).toEqual(["primer-sorteo", "la-segunda"]);
  });

  it("el error se asocia al grupo", () => {
    render(<SelectorModalidades opciones={[TR]} error={msg("jugada.falta_modalidad")} />);
    const grupo = screen.getByRole("group", { name: msg("jugada.campo_modalidades") });
    expect(grupo.getAttribute("aria-describedby")).toBe("modalidades_ayuda modalidades_error");
    expect(screen.getByText(msg("jugada.falta_modalidad"))).toBeTruthy();
  });
});
