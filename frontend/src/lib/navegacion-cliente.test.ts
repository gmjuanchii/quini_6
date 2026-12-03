// [005] AC-2.8, AC-4.7, R-23, T032: un solo escucha de clics; las guardas deciden antes que el aviso.
import { afterEach, describe, expect, it, vi } from "vitest";

import { alEmpezarNavegacion, registrarGuarda, reiniciarParaPruebas } from "./navegacion-cliente";

afterEach(() => {
  reiniciarParaPruebas();
  document.body.innerHTML = "";
});

function enlace(href: string, atributos: Record<string, string> = {}) {
  const a = document.createElement("a");
  a.href = href;
  for (const [k, v] of Object.entries(atributos)) a.setAttribute(k, v);
  a.textContent = "ir";
  document.body.append(a);
  return a;
}

function clic(a: HTMLElement, opciones: MouseEventInit = {}) {
  const evento = new MouseEvent("click", {
    bubbles: true,
    cancelable: true,
    button: 0,
    ...opciones,
  });
  a.dispatchEvent(evento);
  return evento;
}

describe("navegacion-cliente", () => {
  it("avisa en un clic primario a otra dirección interna", () => {
    const aviso = vi.fn();
    alEmpezarNavegacion(aviso);
    clic(enlace("/otra/"));
    expect(aviso).toHaveBeenCalledTimes(1);
  });

  it("no avisa con teclas modificadoras, enlaces externos, target, download ni solo fragmento", () => {
    const aviso = vi.fn();
    alEmpezarNavegacion(aviso);
    clic(enlace("/otra/"), { ctrlKey: true });
    clic(enlace("https://ejemplo.invalid/"));
    clic(enlace("/otra/", { target: "_blank" }));
    clic(enlace("/archivo.csv", { download: "" }));
    clic(enlace(`${window.location.pathname}#seccion`));
    expect(aviso).not.toHaveBeenCalled();
  });

  it("una guarda que devuelve false cancela la navegación y el aviso", () => {
    const aviso = vi.fn();
    alEmpezarNavegacion(aviso);
    registrarGuarda(() => false);
    const evento = clic(enlace("/otra/"));
    expect(evento.defaultPrevented).toBe(true);
    expect(aviso).not.toHaveBeenCalled();
  });

  it("instala un único escucha en fase de captura", () => {
    const agregar = vi.spyOn(document, "addEventListener");
    alEmpezarNavegacion(() => {});
    registrarGuarda(() => true);
    expect(agregar.mock.calls.filter(([tipo]) => tipo === "click")).toEqual([
      ["click", expect.any(Function), true],
    ]);
    agregar.mockRestore();
  });
});
