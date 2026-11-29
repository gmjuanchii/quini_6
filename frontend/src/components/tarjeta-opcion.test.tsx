// [004] FR-001, AC-3.1: TarjetaOpcion (T078), mismo marcado que templates/ui/_tarjeta_opcion.html.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { TarjetaOpcion } from "./tarjeta-opcion";

afterEach(cleanup);

const OPCION = {
  clave: "sorteos",
  titulo: msg("adm.opcion_sorteos"),
  descripcion: msg("adm.opcion_sorteos_ayuda"),
  href: "/administracion/concursos/",
};

describe("TarjetaOpcion", () => {
  it("toda la tarjeta es un enlace con h2 y p", () => {
    const { container } = render(<TarjetaOpcion opcion={OPCION} />);
    const enlace = container.querySelector("a")!;
    expect(enlace.getAttribute("href")).toBe("/administracion/concursos/");
    expect(enlace.querySelector("h2")?.textContent).toBe(OPCION.titulo);
    expect(enlace.querySelector("p")?.textContent).toBe(OPCION.descripcion);
    expect(container.querySelectorAll("a")).toHaveLength(1);
  });

  it("nombre accesible = título y descripción por aria-describedby", () => {
    render(<TarjetaOpcion opcion={OPCION} />);
    const enlace = screen.getByRole("link", { name: OPCION.titulo });
    const ayuda = document.getElementById(enlace.getAttribute("aria-describedby")!);
    expect(ayuda?.textContent).toBe(OPCION.descripcion);
  });
});
