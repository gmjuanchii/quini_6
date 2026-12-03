// [005] AC-1.9, UX-A11Y-04, FR-007 (T016): el enlace del logotipo se nombra con su texto visible
// "QUINI_6"; el isotipo "Q6" queda oculto para los lectores y la marca no se traduce. Mismo marcado
// que el enlace de templates/base.html (tests/integration/test_005_hu01_correcciones.py).
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { EnlaceInicio, Logotipo } from "./marca";

afterEach(cleanup);

describe("Logotipo", () => {
  it("es una imagen llamada QUINI_6 con el isotipo Q6 oculto", () => {
    const { container } = render(<Logotipo />);
    expect(screen.getByRole("img", { name: "QUINI_6" })).toBeTruthy();
    const isotipo = Array.from(container.querySelectorAll("text")).find(
      (t) => t.textContent === "Q6",
    );
    expect(isotipo?.getAttribute("aria-hidden")).toBe("true");
  });
});

describe("EnlaceInicio", () => {
  it("lleva al inicio con el nombre visible, sin aria-label y sin traducir", () => {
    render(<EnlaceInicio />);
    const enlace = screen.getByRole("link", { name: "QUINI_6" });
    expect(enlace.getAttribute("href")).toBe("/");
    expect(enlace.hasAttribute("aria-label")).toBe(false);
    expect(enlace.getAttribute("translate")).toBe("no");
  });
});
