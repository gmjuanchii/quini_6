// [004] FR-033, AC-7.1 (T160): InsigniaRevision, mismo marcado que
// templates/ui/_insignia_revision.html: icono decorativo + texto; nunca solo color.
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { InsigniaRevision } from "./insignia-revision";

afterEach(cleanup);

describe("InsigniaRevision", () => {
  it.each([
    ["CON_ERRORES", "Con errores bloqueantes: 2 bloques", "revision-error", "circle-x", "danger"],
    ["LISTO", "Listo para publicar: 8 bloques", "revision-listo", "circle-check", "success"],
    ["SIN_PENDIENTES", "Sin pendientes", "revision-sin-pendientes", "circle-dashed", "neutral"],
  ])("%s", (situacion, texto, clase, icono, tono) => {
    const { container } = render(
      <InsigniaRevision revision={{ situacion, texto, bloques: 0, clase, icono }} />,
    );
    const insignia = container.querySelector(`[data-revision="${situacion}"]`)!;
    expect(insignia.textContent).toBe(texto);
    expect(insignia.className).toContain(`bg-${tono}-soft`);
    expect(insignia.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
  });
});
