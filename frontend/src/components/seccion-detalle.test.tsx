// [005] RN-07, T032: SeccionDetalle es una section nombrada por su título.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { SeccionDetalle } from "./seccion-detalle";

afterEach(cleanup);

describe("SeccionDetalle", () => {
  it.each([2, 3] as const)("nivel %i: region con el nombre del título", (nivel) => {
    render(
      <SeccionDetalle id="fuentes" titulo="Fuentes" nivel={nivel}>
        <p>contenido</p>
      </SeccionDetalle>,
    );
    const region = screen.getByRole("region", { name: "Fuentes" });
    expect(region.getAttribute("aria-labelledby")).toBe("fuentes");
    expect(screen.getByRole("heading", { level: nivel }).textContent).toBe("Fuentes");
  });
});
