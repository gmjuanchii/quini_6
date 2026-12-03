// [005] AC-4.7, FR-028, T032: aviso de cambios sin guardar.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { alEmpezarNavegacion, reiniciarParaPruebas } from "@/lib/navegacion-cliente";

import { AvisoCambios } from "./aviso-cambios";

afterEach(() => {
  cleanup();
  reiniciarParaPruebas();
  vi.restoreAllMocks();
});

function formulario() {
  render(
    <>
      <a href="/otra-pagina/">Resultados</a>
      <AvisoCambios mensaje="Hay cambios sin guardar. ¿Salir de todos modos?">
        <form onSubmit={(e) => e.preventDefault()}>
          <label htmlFor="n">Número</label>
          <input id="n" />
          <a href="/volver-sin-guardar/" data-cancelar="">
            Cancelar
          </a>
          <button type="submit">Guardar</button>
        </form>
      </AvisoCambios>
    </>,
  );
}

function salir() {
  const evento = new Event("beforeunload", { cancelable: true });
  window.dispatchEvent(evento);
  return evento;
}

describe("AvisoCambios", () => {
  it("sin cambios no avisa al salir", () => {
    formulario();
    expect(salir().defaultPrevented).toBe(false);
  });

  it("con un cambio avisa al salir; al enviar deja de avisar", () => {
    formulario();
    fireEvent.input(screen.getByLabelText("Número"), { target: { value: "7" } });
    expect(salir().defaultPrevented).toBe(true);
    fireEvent.submit(screen.getByRole("button", { name: "Guardar" }).closest("form")!);
    expect(salir().defaultPrevented).toBe(false);
  });

  it("sin conexión el envío no sale: los cambios siguen sin guardar", () => {
    vi.spyOn(navigator, "onLine", "get").mockReturnValue(false);
    formulario();
    fireEvent.input(screen.getByLabelText("Número"), { target: { value: "7" } });
    fireEvent.submit(screen.getByRole("button", { name: "Guardar" }).closest("form")!);
    expect(salir().defaultPrevented).toBe(true);
  });

  it("con un cambio confirma antes de un enlace interno; si se cancela, el indicador no aparece", () => {
    const aviso = vi.fn();
    alEmpezarNavegacion(aviso);
    const confirmar = vi.spyOn(window, "confirm").mockReturnValue(false);
    formulario();
    fireEvent.input(screen.getByLabelText("Número"), { target: { value: "7" } });
    fireEvent.click(screen.getByRole("link", { name: "Resultados" }));
    expect(confirmar).toHaveBeenCalledWith("Hay cambios sin guardar. ¿Salir de todos modos?");
    expect(aviso).not.toHaveBeenCalled();
  });

  it("'Cancelar' sale sin preguntar", () => {
    const confirmar = vi.spyOn(window, "confirm");
    formulario();
    fireEvent.input(screen.getByLabelText("Número"), { target: { value: "7" } });
    fireEvent.click(screen.getByRole("link", { name: "Cancelar" }));
    expect(confirmar).not.toHaveBeenCalled();
  });
});
