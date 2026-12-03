// [003] AC-9.1, AC-9.2: mismas reglas que quini6/tablas.py (tests/unit/test_templatetags_ui.py).
import { describe, expect, it } from "vitest";

import { conParametros, encabezados, paginasVisibles } from "./tablas";

describe("conParametros", () => {
  it("aplica cambios, quita vacíos y nunca conserva _interfaz", () => {
    expect(
      conParametros({ estado: "con-error", orden: "", _interfaz: "django" }, { pagina: 2 }),
    ).toBe("?estado=con-error&pagina=2");
    expect(conParametros({ pagina: "3" }, { pagina: null })).toBe("?");
  });
});

describe("encabezados", () => {
  const columnas = [
    { id: "fecha", texto: "Fecha", ordenable: true },
    { id: "ejecutada_por", texto: "Ejecutada por" },
    { id: "estado", texto: "Estado", ordenable: true },
  ];

  it("la columna ordenada ofrece el sentido contrario y vuelve a la página 1", () => {
    const [fecha, ejecutada, estado] = encabezados(
      { pagina: "2", estado: "en-curso" },
      columnas,
      "-fecha",
    );
    expect(fecha).toMatchObject({ sentido: "descending", href: "?estado=en-curso&orden=fecha" });
    expect(ejecutada?.href).toBeUndefined();
    expect(estado).toMatchObject({ sentido: undefined, href: "?estado=en-curso&orden=estado" });
  });

  it("ascendente pasa a descendente", () => {
    expect(encabezados({}, columnas, "estado")[2]).toMatchObject({
      sentido: "ascending",
      href: "?orden=-estado",
    });
  });
});

// [005] RN-10, T055: ventana de la paginación única (la misma regla que quini6/templatetags/ui.py).
describe("paginasVisibles", () => {
  const ver = (p: number, m: number) =>
    paginasVisibles(p, m).map((v) => (v ? `${v.n}${v.vecina ? "v" : ""}` : "…"));
  it("primera, última, actual ± 1 y saltos", () => {
    expect(ver(5, 12)).toEqual(["1", "…", "4v", "5", "6v", "…", "12"]);
    expect(ver(1, 3)).toEqual(["1", "2v", "3"]);
    expect(ver(2, 12)).toEqual(["1", "2", "3v", "…", "12"]);
  });
});
