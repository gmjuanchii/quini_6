// [005] RN-09, RN-02, T032: Confirmacion con "Cancelar" primero, secundario y con el foco inicial.
import { cleanup, render, screen } from "@testing-library/react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { Confirmacion } from "./confirmacion";

afterEach(cleanup);

describe("Confirmacion", () => {
  it("pregunta, datos, aviso y pie con Cancelar antes de la acción destructiva", () => {
    render(
      <Confirmacion
        titulo="¿Eliminar el sorteo N.º 3319?"
        datos={[{ rotulo: "Fecha", valor: "28/11/2026" }]}
        consecuencia={{ variante: "danger", texto: msg("eliminar.irreversible") }}
        accion={{ texto: msg("eliminar.accion"), variante: "destructivo", icono: "trash-2" }}
        cancelar="/administracion/concursos/3319/"
        accionFormulario="/administracion/concursos/3319/eliminar/"
      />,
    );
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(
      "¿Eliminar el sorteo N.º 3319?",
    );
    const cancelar = screen.getByRole("link", { name: msg("rot.cancelar") });
    const accion = screen.getByRole("button", { name: msg("eliminar.accion") });
    expect(cancelar.getAttribute("data-variante")).toBe("secundario");
    expect(accion.getAttribute("data-variante")).toBe("destructivo");
    expect(accion.querySelector("svg")).toBeTruthy();
    expect(
      cancelar.compareDocumentPosition(accion) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
  });

  it("el HTML del servidor da el foco inicial a Cancelar (autofocus)", () => {
    const html = renderToStaticMarkup(
      <Confirmacion
        titulo="¿Publicar números de Revancha?"
        accion={{ texto: "Publicar", variante: "principal" }}
        cancelar="/x/"
        accionFormulario="/x/publicar/"
      />,
    );
    expect(html).toMatch(/<a[^>]*autofocus=""[^>]*>Cancelar<\/a>/);
  });
});
