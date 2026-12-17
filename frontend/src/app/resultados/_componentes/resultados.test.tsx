// 16/12/2026: en el detalle abierto desde la Simulación, los números de la combinación se marcan
// como en la comparación de una jugada (como `class="sale"` en templates/resultados/_hoja.html).
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { Bolillas } from "./resultados";

afterEach(cleanup);

describe("Bolillas", () => {
  it("sin acertados, ninguna marcada", () => {
    render(<Bolillas numeros={[3, 7, 11]} rotulo="Sorteo" />);
    for (const li of within(screen.getByRole("list", { name: "Sorteo" })).getAllByRole(
      "listitem",
    )) {
      expect(li.className).toBe("bolilla");
    }
  });

  it("marca solo las de la combinación, también para lectores", () => {
    render(<Bolillas numeros={[3, 7, 11]} rotulo="Sorteo" acertados={[7, 40]} />);
    const [tres, siete, once] = within(screen.getByRole("list", { name: "Sorteo" })).getAllByRole(
      "listitem",
    );
    expect(siete!.className).toBe("bolilla bolilla--acertada");
    expect(siete!.textContent).toBe(`07 ${msg("rot.acertado")}`);
    expect(tres!.className).toBe("bolilla");
    expect(once!.textContent).toBe("11");
  });
});
