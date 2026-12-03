// [005] AC-2.8, T032: marcador de carga anunciado, con el icono decorativo que gira con motion-safe.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { Cargando } from "./cargando";

afterEach(cleanup);

describe("Cargando", () => {
  it("role status con 'Cargando…' y el icono solo con motion-safe", () => {
    render(<Cargando />);
    const estado = screen.getByRole("status");
    expect(estado.textContent).toBe(msg("gral.cargando"));
    const icono = estado.querySelector("svg")!;
    expect(icono.getAttribute("aria-hidden")).toBe("true");
    expect(icono.getAttribute("class")).toContain("motion-safe:animate-spin");
  });
});
