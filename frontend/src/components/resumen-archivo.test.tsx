// [004] AC-1.2, AC-1.3, contracts/componentes.md § 1: ResumenArchivo (T032), mismo marcado que
// templates/ui/_resumen_archivo.html.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { type ArchivoCarga, ResumenArchivo } from "./resumen-archivo";

afterEach(cleanup);

const REVISION: ArchivoCarga = {
  orden: 2,
  nombre: "parcial-3.0.csv",
  tamano: 19_739,
  version_contrato: "3.0",
  filas: 18,
  sorteos: 2,
  crear: 2,
  reemplazar: 0,
  sin_cambios: 0,
  no_cargar: 0,
  legible: true,
  motivo_texto: null,
  insignia_texto: msg("carga.estado_en_revision"),
  insignia_variante: "neutral",
  errores: {
    elementos: [
      {
        fila: 12,
        columna: "numero_3",
        codigo: "VALOR",
        texto: "Fila 12: el valor 47 de numero_3 no es un número del 00 al 45",
      },
    ],
    pagina: 1,
    paginas: 1,
    total: 1,
    tiene_anterior: false,
    tiene_siguiente: false,
  },
  advertencias: [{ codigo: "X", texto: "Aviso de prueba", sorteo: 3423, fila: null }],
  sorteos_detalle: [
    { numero: 3422, resultado: "CREAR", resultado_texto: "Se crea", motivo_texto: null },
  ],
};

describe("ResumenArchivo", () => {
  it("h3 por archivo, insignia como texto y conteos en una lista de definición", () => {
    const { container } = render(<ResumenArchivo archivo={REVISION} />);
    expect(screen.getByRole("heading", { level: 3, name: "parcial-3.0.csv" })).toBeTruthy();
    expect(screen.getByText(msg("carga.estado_en_revision"))).toBeTruthy();
    const dl = container.querySelector("dl")!;
    for (const clave of [
      "carga.col_version",
      "carga.col_filas",
      "carga.col_crear",
      "carga.col_reemplazar",
      "carga.col_sin_cambios",
      "carga.col_no_cargar",
    ] as const) {
      expect(within(dl as HTMLElement).getByText(msg(clave))).toBeTruthy();
    }
  });

  it("tabla de errores con caption y advertencias en lista", () => {
    const { container } = render(<ResumenArchivo archivo={REVISION} />);
    const tabla = screen.getByRole("table");
    expect(container.querySelector("caption")?.textContent).toContain(msg("carga.errores_fila"));
    expect(within(tabla).getByText(/Fila 12: el valor 47/)).toBeTruthy();
    expect(screen.getByText(/Aviso de prueba/)).toBeTruthy();
  });

  it("en el resumen final, el resultado y la descarga", () => {
    render(
      <ResumenArchivo
        archivo={{
          ...REVISION,
          insignia_texto: msg("carga.archivo_con_advertencias"),
          insignia_variante: "warning",
          resultado: "CARGADO_CON_ADVERTENCIAS",
          resultado_texto: msg("carga.archivo_con_advertencias"),
          descarga: "/administracion/cargas/1/archivos/2/",
          procesado_en: "2026-11-26T10:00:00-03:00",
        }}
      />,
    );
    const enlace = screen.getByRole("link", {
      name: msg("carga.descargar", { nombre: "parcial-3.0.csv" }),
    });
    expect(enlace.getAttribute("href")).toBe("/administracion/cargas/1/archivos/2/");
  });
});
