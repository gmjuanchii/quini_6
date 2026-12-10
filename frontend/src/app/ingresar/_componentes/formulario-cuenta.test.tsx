// Rediseño de Crear cuenta (09/12/2026): requisitos marcados al escribir, contraseña repetida y
// validación previa con los textos de Django.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import { msg } from "@/lib/mensajes";

import { FormularioCuenta } from "./formulario-cuenta";

afterEach(cleanup);

function dibujar() {
  const accion = vi.fn(async () => ({ errores: {} }));
  const { container } = render(<FormularioCuenta accion={accion} registro csrf="x" />);
  const contrasena = screen.getByLabelText(msg("rot.contrasena")) as HTMLInputElement;
  const repetida = screen.getByLabelText(msg("rot.repetir_contrasena")) as HTMLInputElement;
  return { container, contrasena, repetida, accion };
}

it("marca los requisitos y la coincidencia mientras se escribe", () => {
  const { container, contrasena, repetida } = dibujar();
  expect(contrasena.getAttribute("aria-describedby")).toBe("id_password_requisitos");
  expect(container.querySelectorAll("[data-cumple]")).toHaveLength(0);
  fireEvent.change(contrasena, { target: { value: "quini6" } });
  const cumplidos = [...container.querySelectorAll("[data-requisito][data-cumple]")].map((li) =>
    li.getAttribute("data-requisito"),
  );
  expect(cumplidos).toEqual(["minuscula", "numero"]);
  fireEvent.change(contrasena, { target: { value: "Quini-6-segura" } });
  expect(container.querySelectorAll("[data-requisito][data-cumple]")).toHaveLength(5);
  expect(container.querySelector("[data-coincide]")).toBeNull();
  fireEvent.change(repetida, { target: { value: "Quini-6-segura" } });
  expect(screen.getByText(msg("cuenta.contrasenas_coinciden"))).toBeTruthy();
});

it("no envía una contraseña sin los requisitos ni distinta de la repetida", () => {
  const { container, contrasena, repetida } = dibujar();
  fireEvent.change(screen.getByLabelText(msg("rot.correo")), {
    target: { value: "ana@prueba.local" },
  });
  fireEvent.change(contrasena, { target: { value: "quini6" } });
  fireEvent.change(repetida, { target: { value: "otra" } });
  fireEvent.submit(container.querySelector("form")!);
  expect(screen.getByText(msg("cuenta.contrasena_insegura"))).toBeTruthy();
  expect(screen.getByText(msg("cuenta.contrasenas_distintas"))).toBeTruthy();
  expect(contrasena.getAttribute("aria-describedby")).toBe("id_password_requisitos id_password_error");
});
