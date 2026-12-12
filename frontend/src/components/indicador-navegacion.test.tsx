// [005] AC-2.8, R-23, T032: el indicador solo aparece durante una navegación del cliente.
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { reiniciarParaPruebas } from "@/lib/navegacion-cliente";

import { IndicadorNavegacion } from "./indicador-navegacion";

const navegacion = vi.hoisted(() => ({ ruta: "/resultados/", busqueda: "" }));
vi.mock("next/navigation", () => ({
  usePathname: () => navegacion.ruta,
  useSearchParams: () => new URLSearchParams(navegacion.busqueda),
}));

afterEach(() => {
  cleanup();
  reiniciarParaPruebas();
  navegacion.ruta = "/resultados/";
});

const marcador = <div role="status">Cargando…</div>;

describe("IndicadorNavegacion", () => {
  it("inactivo no dibuja nada", () => {
    render(<IndicadorNavegacion marcador={marcador} />);
    expect(screen.queryByRole("status")).toBeNull();
  });

  it("un clic en un enlace interno lo muestra; al cambiar la dirección se oculta", () => {
    const { rerender } = render(
      <>
        <a href="/estadisticas/">Estadísticas</a>
        <IndicadorNavegacion marcador={marcador} />
      </>,
    );
    fireEvent.click(screen.getByRole("link", { name: "Estadísticas" }));
    expect(screen.getByRole("status").textContent).toBe("Cargando…");
    navegacion.ruta = "/estadisticas/";
    act(() => {
      rerender(
        <>
          <a href="/estadisticas/">Estadísticas</a>
          <IndicadorNavegacion marcador={marcador} />
        </>,
      );
    });
    expect(screen.queryByRole("status")).toBeNull();
  });

  it("un clic con una tecla modificadora no lo muestra", () => {
    render(
      <>
        <a href="/estadisticas/">Estadísticas</a>
        <IndicadorNavegacion marcador={marcador} />
      </>,
    );
    fireEvent.click(screen.getByRole("link", { name: "Estadísticas" }), { ctrlKey: true });
    expect(screen.queryByRole("status")).toBeNull();
  });

  it("un clic en una descarga (download) no lo muestra: no cambia la dirección", () => {
    render(
      <>
        <a href="/administracion/extracciones/1/csv/" download>
          Descargar CSV
        </a>
        <IndicadorNavegacion marcador={marcador} />
      </>,
    );
    fireEvent.click(screen.getByRole("link", { name: "Descargar CSV" }));
    expect(screen.queryByRole("status")).toBeNull();
  });
});
