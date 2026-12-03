// [005] AC-1.6, UX-PAR-02 (T016); RN-05, AC-6.6 (T106): el estado de un bloque del panel con la
// insignia común de ui/patrones.md § 4.5 y, si corresponde, "corrección en preparación" (info),
// como templates/resultados/admin/_estado.html (mismo texto y marcado).
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { EstadoBloque } from "./estado-bloque";

afterEach(cleanup);

const publicado = { codigo: "PUBLICADO", texto: "Publicado" };

describe("EstadoBloque", () => {
  it("un bloque publicado con corrección en preparación lo indica junto a su estado", () => {
    const { container } = render(<EstadoBloque estado={publicado} correccionEnPreparacion />);
    const insignias = Array.from(container.querySelectorAll("[data-insignia]"));
    expect(insignias.map((i) => i.className.match(/bg-\w+-soft/)?.[0])).toEqual([
      "bg-success-soft",
      "bg-info-soft",
    ]);
    expect(screen.getByText(msg("rot.adm_correccion_insignia"))).toBeTruthy();
    expect(container.textContent).toBe(`Publicado ${msg("rot.adm_correccion_insignia")}`);
  });

  it.each([
    ["SIN_CARGAR", "bg-neutral-soft"],
    ["BORRADOR", "bg-warning-soft"],
    ["OBSERVADO", "bg-warning-soft"],
    ["EN_REVISION", "bg-warning-soft"],
  ])("%s con su variante", (codigo, clase) => {
    const { container } = render(
      <EstadoBloque estado={{ codigo, texto: codigo }} correccionEnPreparacion={false} />,
    );
    expect(container.querySelector("[data-insignia]")!.className).toContain(clase);
    expect(container.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
  });
});
