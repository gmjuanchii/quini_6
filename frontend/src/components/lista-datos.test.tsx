// [005] RN-08, T032: ListaDatos apilada y en línea, con el contenido de usuario marcado.
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { ListaDatos } from "./lista-datos";

afterEach(cleanup);

describe("ListaDatos", () => {
  it("un par dt/dd por dato; en línea con su clase; el de usuario pasa de línea", () => {
    const { container } = render(
      <ListaDatos
        enLinea
        datos={[
          { rotulo: "Fecha", valor: "28/11/2026" },
          { rotulo: "Cuenta", valor: "una.cuenta.muy.larga@e2e.local", usuario: true },
        ]}
      />,
    );
    const dl = container.querySelector("dl")!;
    expect(dl.classList.contains("lista-datos--en-linea")).toBe(true);
    expect(Array.from(dl.querySelectorAll("dt")).map((d) => d.textContent)).toEqual([
      "Fecha",
      "Cuenta",
    ]);
    expect(dl.querySelectorAll("dd")[1]?.className).toBe("contenido-usuario");
  });
});
