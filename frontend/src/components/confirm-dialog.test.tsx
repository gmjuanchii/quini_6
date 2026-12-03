// [005] AC-3.5, FR-012, T063: ConfirmDialog dibuja la Confirmacion recibida como children, la nombra
// con su h1, Escape cierra (vuelve atrás) y el desplazamiento queda contenido en el diálogo.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ConfirmDialog } from "./confirm-dialog";

const atras = vi.fn();
vi.mock("next/navigation", () => ({
  useRouter: () => ({ back: atras, push: vi.fn(), refresh: vi.fn() }),
}));

afterEach(() => {
  cleanup();
  atras.mockClear();
});

function abrir() {
  render(
    <ConfirmDialog>
      <div data-confirmacion="">
        <h1 id="confirmacion-titulo">¿Eliminar la extracción del 21/11/2026 12:15?</h1>
        <a href="#cancelar" data-cancelar="">
          Cancelar
        </a>
        <button type="submit">Eliminar</button>
      </div>
    </ConfirmDialog>,
  );
  return screen.getByRole("alertdialog");
}

describe("ConfirmDialog", () => {
  it("dibuja los children y toma el nombre del h1 de la confirmación", () => {
    const dialogo = abrir();
    expect(dialogo.getAttribute("aria-labelledby")).toBe("confirmacion-titulo");
    expect(screen.getByRole("alertdialog", { name: /¿Eliminar la extracción/ })).toBe(dialogo);
    expect(screen.getByRole("button", { name: "Eliminar" })).toBeTruthy();
  });

  it("el foco inicial está en Cancelar", () => {
    abrir();
    expect(document.activeElement).toBe(screen.getByRole("link", { name: "Cancelar" }));
  });

  it("Escape cierra sin efecto y vuelve atrás", () => {
    const dialogo = abrir();
    fireEvent.keyDown(dialogo, { key: "Escape" });
    expect(atras).toHaveBeenCalledTimes(1);
  });

  it("Cancelar cierra sin seguir el enlace", () => {
    abrir();
    fireEvent.click(screen.getByRole("link", { name: "Cancelar" }));
    expect(atras).toHaveBeenCalledTimes(1);
  });

  it("contiene el desplazamiento (overscroll-behavior: contain)", () => {
    expect(abrir().className).toContain("overscroll-contain");
  });
});
