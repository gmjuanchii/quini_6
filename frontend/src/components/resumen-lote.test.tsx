// [004] AC-8.2, AC-8.3, AC-8.5 (T175): ResumenLote, mismo marcado que templates/ui/_resumen_lote.html
// (tests/integration/test_004_lote.py comprueba el de Django).
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { ResumenLote, type PublicacionLote } from "./resumen-lote";

afterEach(cleanup);

const LOTE = {
  id: 1,
  estado: "PREPARADA",
  estado_texto: "Por confirmar",
  conteos: {
    sorteos: 2,
    bloques: 5,
    correcciones: 1,
    con_advertencias: 1,
    fuera: 1,
    por_modalidad: [
      { modalidad: "PRIMER_SORTEO", modalidad_texto: "Primer Sorteo", numeros: 2, premios: 3 },
    ],
  },
  fuera: {
    elementos: [
      {
        numero: 3420,
        bloques: [
          { modalidad_texto: "Primer Sorteo", bloque_texto: "Números", motivos: ["Observado: x"] },
        ],
      },
    ],
    pagina: 1,
    paginas: 1,
    total: 1,
    tiene_anterior: false,
    tiene_siguiente: false,
  },
  advertencias: [
    {
      numero: 3421,
      modalidad_texto: "La Segunda",
      bloque_texto: "Números",
      textos: ["Sin corroborar"],
    },
  ],
  publicados: [],
} as unknown as PublicacionLote;

describe("ResumenLote", () => {
  it("conteos, tabla por modalidad, quedan fuera y advertencias", () => {
    const { container } = render(<ResumenLote lote={LOTE} />);
    expect(container.querySelector("dl")?.textContent).toContain(msg("lote.conteo_bloques"));
    expect(screen.getByRole("table", { name: msg("lote.por_modalidad") })).toBeTruthy();
    expect(screen.getByRole("heading", { level: 2, name: msg("lote.fuera") })).toBeTruthy();
    expect(screen.getByRole("heading", { level: 3, name: "Sorteo N.º 3420" })).toBeTruthy();
    expect(container.textContent).toContain("Observado: x");
    expect(screen.getByRole("heading", { level: 2, name: msg("lote.advertencias") })).toBeTruthy();
  });
});
