// [004] AC-1.1, AC-1.11, contracts/componentes.md § 1: SelectorArchivos (T032), mismo marcado que
// templates/ui/_selector_archivos.html.
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { SelectorArchivos, validarArchivos } from "./selector-archivos";

afterEach(cleanup);

const LIMITES = { archivos: 20, bytes_archivo: 5 * 1024 * 1024, bytes_lote: 50 * 1024 * 1024 };

function archivo(nombre: string, bytes: number): File {
  const contenido = new File(["x"], nombre, { type: "text/csv" });
  Object.defineProperty(contenido, "size", { value: bytes });
  return contenido;
}

function elegir(campo: HTMLInputElement, archivos: File[]) {
  Object.defineProperty(campo, "files", { value: archivos, configurable: true });
  fireEvent.change(campo);
}

describe("SelectorArchivos", () => {
  it("campo de archivos múltiple con su etiqueta y ayuda", () => {
    render(<SelectorArchivos limites={LIMITES} />);
    const campo = screen.getByLabelText(msg("carga.archivos")) as HTMLInputElement;
    expect(campo.type).toBe("file");
    expect(campo.name).toBe("archivos");
    expect(campo.multiple).toBe(true);
    expect(campo.accept).toBe(".csv,text/csv");
    expect(campo.getAttribute("aria-describedby")).toContain("_ayuda");
  });

  it("[005] AC-4.3: área rotulada que envuelve el control, con rótulo y ayuda visibles", () => {
    render(<SelectorArchivos limites={LIMITES} />);
    const campo = screen.getByLabelText(msg("carga.archivos")) as HTMLInputElement;
    const area = campo.closest("label")!;
    expect(area.className).toContain("selector-archivos");
    expect(area.textContent).toContain(msg("carga.archivos"));
    expect(area.textContent).toContain(msg("carga.archivos_ayuda"));
    // Se nombra solo con el rótulo (la ayuda lo describe).
    expect(campo.getAttribute("aria-labelledby")).toBe("id_archivos_rotulo");
    expect(campo.getAttribute("aria-describedby")).toBe("id_archivos_ayuda");
  });

  it("lista los archivos elegidos en una región aria-live", () => {
    const { container } = render(<SelectorArchivos limites={LIMITES} />);
    const campo = screen.getByLabelText(msg("carga.archivos")) as HTMLInputElement;
    elegir(campo, [archivo("valido-3.0.csv", 29_652), archivo("parcial-3.0.csv", 19_739)]);
    const region = container.querySelector('[aria-live="polite"]')!;
    expect(region.textContent).toContain(msg("carga.elegidos"));
    expect(region.querySelectorAll("li")).toHaveLength(2);
    expect(region.textContent).toContain("valido-3.0.csv");
  });

  it("validación previa con los textos del catálogo, asociada al campo", () => {
    render(<SelectorArchivos limites={LIMITES} />);
    const campo = screen.getByLabelText(msg("carga.archivos")) as HTMLInputElement;
    elegir(campo, [archivo("grande.csv", 6 * 1024 * 1024)]);
    // [005] T134: la página normaliza U+00A0 a espacio; el texto buscado, no.
    const texto = msg("carga.archivo_excedido", { nombre: "grande.csv" }).replace(/ /g, " ");
    expect(screen.getByText(texto)).toBeTruthy();
    expect(campo.getAttribute("aria-invalid")).toBe("true");
    expect(campo.getAttribute("aria-describedby")).toContain("_error");
  });

  it("al enviar con un límite excedido, no se envía y el foco vuelve al campo", () => {
    let enviado = false;
    render(
      <form
        onSubmit={(e) => {
          e.preventDefault();
          enviado = true;
        }}
      >
        <SelectorArchivos limites={LIMITES} />
        <button type="submit">enviar</button>
      </form>,
    );
    const campo = screen.getByLabelText(msg("carga.archivos")) as HTMLInputElement;
    Object.defineProperty(campo, "files", {
      value: Array.from({ length: 21 }, (_, i) => archivo(`a${i}.csv`, 10)),
      configurable: true,
    });
    fireEvent.submit(campo.form!);
    expect(enviado).toBe(false);
    expect(document.activeElement).toBe(campo);
    expect(screen.getByText(msg("carga.lote_excedido").replace(/ /g, " "))).toBeTruthy();
  });

  it("mismo orden de los límites que Django", () => {
    expect(validarArchivos([], LIMITES)).toBe("");
    expect(validarArchivos([{ name: "a.csv", size: 51 * 1024 * 1024 }], LIMITES)).toBe(
      msg("carga.lote_excedido"),
    );
  });
});
