// [005] RN-05, T103, ui/patrones.md § 4.5: insignia de estado (texto + icono + color; nunca solo
// color). Las filas de bloque, revisión y completitud las arma Django (resultados/templatetags,
// `estado.clase`/`icono` de la API) y se dibujan con `Insignia`; las de extracción, con `StatusBadge`.
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { ICONO_ETIQUETA, Insignia, StatusBadge, type Etiqueta } from "./status-badge";

afterEach(cleanup);

describe("StatusBadge (extracción, § 4.5)", () => {
  it.each([
    ["en_curso", "info", "loader-circle"],
    ["finalizada", "success", "circle-check"],
    ["con_advertencias", "warning", "triangle-alert"],
    ["sin_sorteos", "neutral", "circle-dashed"],
    ["con_error", "danger", "circle-x"],
  ] as const)("%s → %s con %s", (valor, variante, icono) => {
    expect(ICONO_ETIQUETA[valor]).toBe(icono);
    const etiqueta: Etiqueta = {
      valor,
      slug: valor,
      texto: "Texto",
      explicacion: "Explicación",
      variante,
      requiere_revision: false,
    };
    const { container } = render(<StatusBadge etiqueta={etiqueta} id={1} />);
    const insignia = container.querySelector("[aria-describedby]")!;
    expect(insignia.className).toContain(`bg-${variante}-soft`);
    expect(insignia.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
    expect(insignia.textContent).toBe("Texto");
    // El icono de "En curso" gira solo si no se pidió reducir el movimiento.
    expect(insignia.querySelector("svg")?.getAttribute("class") ?? "").toContain(
      valor === "en_curso" ? "motion-safe:animate-spin" : "size-4",
    );
  });
});

describe("Insignia (bloque, revisión, completitud y jugada, § 4.5)", () => {
  it.each([
    ["Sin cargar", "neutral", "circle-dashed"],
    ["Borrador", "warning", "triangle-alert"],
    ["Publicado", "success", "circle-check"],
    ["Con errores bloqueantes", "danger", "circle-x"],
    ["Corregido", "info", "info"],
  ] as const)("%s → %s", (texto, variante, icono) => {
    const { container } = render(<Insignia texto={texto} variante={variante} icono={icono} />);
    const insignia = container.querySelector("[data-insignia]")!;
    expect(insignia.className).toContain(`bg-${variante}-soft`);
    expect(insignia.className).not.toContain("whitespace-nowrap"); // T018: pasa de línea dentro de sí
    expect(insignia.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
    expect(insignia.textContent).toBe(texto);
  });
});
