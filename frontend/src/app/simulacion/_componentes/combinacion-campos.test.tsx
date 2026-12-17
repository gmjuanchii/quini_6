// [006] T025, HU-01 (ui/patrones.md § 5.6): la rejilla de 6 con sus rótulos y atributos.
// [006] T039, HU-03 (AC-3.1 a AC-3.7): los errores del `422` con el marcado de la plantilla.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import {
  CAMPOS_VACIOS,
  CombinacionCampos,
  erroresEnOrden,
  lineaDeError,
  ResumenErrores,
} from "./combinacion-campos";

/** El catálogo une algunos textos con espacio sin corte; las pruebas lo normalizan. */
const normalizar = (texto: string | null) => (texto ?? "").replace(/\u00a0/g, " ");

afterEach(cleanup);

describe("CombinacionCampos", () => {
  it('fieldset "Combinación" con "Número 1"…"Número 6" (n1…n6) para el teclado numérico', () => {
    render(<CombinacionCampos campos={CAMPOS_VACIOS} />);
    const grupo = screen.getByRole("group", { name: msg("sim.combinacion") });
    expect(grupo.getAttribute("aria-describedby")).toBe("sim-combinacion-ayuda");
    expect(screen.getByText(msg("sim.ayuda_combinacion")).id).toBe("sim-combinacion-ayuda");
    for (let n = 1; n <= 6; n++) {
      const campo = screen.getByLabelText(msg("sim.numero_n", { n })) as HTMLInputElement;
      expect(campo.name).toBe(`n${n}`);
      expect(campo.type).toBe("text");
      expect(campo.inputMode).toBe("numeric");
      expect(campo.maxLength).toBe(2);
      expect(campo.autocomplete).toBe("off");
      expect(campo.value).toBe("");
      expect(campo.getAttribute("aria-invalid")).toBeNull();
    }
  });

  it("conserva los valores recibidos", () => {
    const valores = ["03", "07", "11", "15", "28", "42"];
    render(
      <CombinacionCampos campos={valores.map((valor, i) => ({ nombre: `n${i + 1}`, valor }))} />,
    );
    expect(
      valores.map(
        (_, i) =>
          (screen.getByLabelText(msg("sim.numero_n", { n: i + 1 })) as HTMLInputElement).value,
      ),
    ).toEqual(valores);
  });

  it("con errores: aria-invalid, aria-describedby y las líneas debajo de la rejilla (AC-3.1, AC-3.2)", () => {
    const valores = ["", "07", "11", "15", "7", "42"];
    const errores = {
      n1: msg("sim.falta_numero", { n: 1 }),
      n5: msg("sim.repetido", { nn: "07" }),
    };
    const errorDe = new Map(Object.entries(errores));
    const { container } = render(
      <CombinacionCampos
        campos={valores.map((valor, i) => ({
          nombre: `n${i + 1}`,
          valor,
          error: errorDe.get(`n${i + 1}`),
        }))}
      />,
    );
    const quinto = screen.getByLabelText(msg("sim.numero_n", { n: 5 })) as HTMLInputElement;
    expect(quinto.value).toBe("7"); // AC-3.6: lo ingresado, sin reescribirlo
    expect(quinto.getAttribute("aria-invalid")).toBe("true");
    const linea = document.getElementById(quinto.getAttribute("aria-describedby") ?? "");
    expect(normalizar(linea?.textContent ?? "")).toBe("Número 5: El 07 ya está en la combinación");
    expect(linea?.querySelector("svg[aria-hidden='true']")).not.toBeNull();
    expect(
      screen.getByLabelText(msg("sim.numero_n", { n: 2 })).getAttribute("aria-invalid"),
    ).toBeNull();
    // Debajo de la rejilla, en el orden de los campos.
    const lineas = container.querySelectorAll("[data-errores-combinacion] li");
    expect(Array.from(lineas, (li) => li.textContent)).toEqual([
      lineaDeError({ campo: "n1", mensaje: errores.n1 }),
      lineaDeError({ campo: "n5", mensaje: errores.n5 }),
    ]);
    const rejilla = container.querySelector("[data-campo='n6']")!;
    expect(
      rejilla.compareDocumentPosition(lineas[0]!) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
  });

  it("sin errores no hay líneas ni campos marcados", () => {
    const { container } = render(<CombinacionCampos campos={CAMPOS_VACIOS} />);
    expect(container.querySelector("[data-errores-combinacion]")).toBeNull();
    expect(container.querySelector("[aria-invalid]")).toBeNull();
  });
});

describe("ResumenErrores", () => {
  it('role="alert" con sim.errores_resumen y un enlace por campo, en el orden del formulario (AC-3.7)', () => {
    const errores = erroresEnOrden([
      { campo: "hasta", mensaje: msg("sim.periodo_invertido") },
      { campo: "n4", mensaje: msg("jugada.fuera_de_rango") },
      { campo: "n2", mensaje: msg("sim.repetido", { nn: "07" }) },
      { campo: "x", mensaje: "ignorado" },
    ]);
    render(<ResumenErrores errores={errores} />);
    const resumen = screen.getByRole("alert");
    expect(resumen.textContent).toContain(msg("sim.errores_resumen"));
    const enlaces = within(resumen).getAllByRole("link");
    expect(enlaces.map((a) => a.getAttribute("href"))).toEqual([
      "#sim-n2",
      "#sim-n4",
      "#sim-hasta",
    ]);
    expect(enlaces.at(-1)?.textContent).toBe(
      msg("sim.error_campo", {
        campo: msg("listado.fecha_hasta"),
        mensaje: msg("sim.periodo_invertido"),
      }),
    );
  });

  it("sin errores no dibuja nada", () => {
    const { container } = render(<ResumenErrores errores={[]} />);
    expect(container.innerHTML).toBe("");
  });
});
