// [004] FR-018, AC-2.2, AC-5.3: PanelOrigen (T065), mismo marcado que templates/ui/_panel_origen.html.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { type OrigenBloque, PanelOrigen } from "./panel-origen";

afterEach(cleanup);

export const ORIGEN: OrigenBloque = {
  archivo: "estados-3.0.csv",
  carga: 4,
  descarga: "/administracion/cargas/4/archivos/1/",
  cargado_en: "2026-11-26T10:30:00-03:00",
  cargado_por: "admin1@ejemplo.com",
  version_contrato: "3.0",
  fuente_texto: "numerosganadores.com.ar (19/11/2026)",
  sorteo: {
    estado_texto: "Con inconsistencias",
    motivos: ["Las fuentes informan importes distintos"],
    combina_fuentes: true,
    sin_corroborar: true,
  },
  datos: [
    {
      clave: "UNICO.ganadores",
      rotulo: "Premio Revancha: Ganadores",
      procedencia: ["numerosganadores.com.ar https://… 2026-11-19 10:15:02"],
      discrepancia: null,
      observaciones: [],
      marcas: [msg("carga.marca_sin_corroborar")],
    },
    {
      clave: "PRIMER.importe_individual",
      rotulo: "Primer Premio: Importe individual por ganador",
      procedencia: [msg("carga.marca_calculado", { calculo: "sin ganadores" })],
      discrepancia: null,
      observaciones: [],
      marcas: [msg("carga.marca_calculado", { calculo: "sin ganadores" })],
    },
  ],
};

describe("PanelOrigen", () => {
  it("details con summary 'Origen', cerrado salvo en la publicación", () => {
    const { container, rerender } = render(<PanelOrigen origen={ORIGEN} />);
    const detalles = container.querySelector("details")!;
    expect(detalles.querySelector("summary")?.textContent).toBe(msg("carga.origen"));
    expect(detalles.open).toBe(false);
    rerender(<PanelOrigen origen={ORIGEN} abierto />);
    expect(container.querySelector("details")!.open).toBe(true);
  });

  it("archivo con su descarga, versión y fuente registrada", () => {
    render(<PanelOrigen origen={ORIGEN} abierto />);
    const enlace = screen.getByRole("link", {
      name: msg("carga.descargar", { nombre: "estados-3.0.csv" }),
    });
    expect(enlace.getAttribute("href")).toBe(ORIGEN.descarga);
    expect(screen.getByText(msg("carga.origen_version"))).toBeTruthy();
    expect(screen.getByText("numerosganadores.com.ar (19/11/2026)")).toBeTruthy();
  });

  it("marcas como texto junto al dato", () => {
    const { container } = render(<PanelOrigen origen={ORIGEN} abierto />);
    const fila = container.querySelector('[data-dato-origen="UNICO.ganadores"] th')!;
    expect(fila.textContent).toContain(msg("carga.marca_sin_corroborar"));
  });
});
