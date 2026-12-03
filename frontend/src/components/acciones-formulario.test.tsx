// [005] RN-01, RN-02, T075: "Cancelar" secundario primero en el DOM y la acción a su derecha.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { AccionesFormulario } from "./acciones-formulario";

afterEach(cleanup);

describe("AccionesFormulario", () => {
  it("Cancelar secundario con data-cancelar, antes de la acción", () => {
    const { container } = render(
      <AccionesFormulario cancelar="/mis-jugadas/">
        <button type="submit" data-variante="principal">
          Registrar jugada
        </button>
      </AccionesFormulario>,
    );
    const cancelar = screen.getByRole("link", { name: "Cancelar" });
    expect(cancelar.getAttribute("href")).toBe("/mis-jugadas/");
    expect(cancelar.dataset.variante).toBe("secundario");
    expect(cancelar.hasAttribute("data-cancelar")).toBe(true);
    const pie = container.firstElementChild!;
    expect(pie.className).toContain("acciones-formulario");
    expect(pie.className).toContain("flex-col-reverse");
    expect(pie.firstElementChild).toBe(cancelar);
  });

  it("sin dirección, solo la acción", () => {
    render(
      <AccionesFormulario>
        <button type="submit">Otorgar permiso</button>
      </AccionesFormulario>,
    );
    expect(screen.queryByRole("link")).toBeNull();
  });
});
