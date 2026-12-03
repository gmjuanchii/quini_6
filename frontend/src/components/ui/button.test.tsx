// [005] R-12, T007: `Button` lleva `data-variante` como `templates/ui/_boton.html`; los guiones E2E
// cuentan los principales visibles (RN-01) con `[data-variante="principal"]`.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { Button } from "./button";

afterEach(cleanup);

const VARIANTES = ["principal", "secundario", "destructivo", "fantasma", "enlace"] as const;

describe("Button", () => {
  it.each(VARIANTES)("como botón, data-variante = %s", (variante) => {
    render(<Button variante={variante}>Acción</Button>);
    expect(screen.getByRole("button", { name: "Acción" }).getAttribute("data-variante")).toBe(
      variante,
    );
  });

  it.each(VARIANTES)("como enlace (asChild), data-variante = %s", (variante) => {
    render(
      <Button asChild variante={variante}>
        <a href="/destino/">Ir</a>
      </Button>,
    );
    expect(screen.getByRole("link", { name: "Ir" }).getAttribute("data-variante")).toBe(variante);
  });

  it("sin variante es principal; con la variante de shadcn/ui, su equivalente", () => {
    render(
      <>
        <Button>Por defecto</Button>
        <Button variant="outline">Contorno</Button>
      </>,
    );
    expect(screen.getByRole("button", { name: "Por defecto" }).getAttribute("data-variante")).toBe(
      "principal",
    );
    expect(screen.getByRole("button", { name: "Contorno" }).getAttribute("data-variante")).toBe(
      "secundario",
    );
  });
});
