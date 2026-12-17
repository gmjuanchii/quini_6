// [006] T025, HU-01 (ui/patrones.md § 5.6, § 4.4): columnas, enlace del primer dato, plurales con
// msgCantidad y estado vacío sin acción.
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg, msgCantidad } from "@/lib/mensajes";

import { mensajeVacio, TablaPremios, volverDetalle, type PaginaPremios } from "./tabla-premios";

afterEach(cleanup);

const PREMIOS = [
  {
    concurso: 3200,
    fecha: "2025-10-12",
    modalidad: "REVANCHA",
    modalidad_nombre: "REVANCHA",
    aciertos: 6,
    categoria: "Premio Revancha",
    importe: "1234.56",
    importe_pendiente: false,
    en_revision: false,
  },
  {
    concurso: 3100,
    fecha: "2025-03-02",
    modalidad: "SIEMPRE_SALE",
    modalidad_nombre: "SIEMPRE SALE",
    aciertos: 1,
    categoria: "Premio Siempre Sale",
    importe: null,
    importe_pendiente: true,
    en_revision: false,
  },
];

const UNA_PAGINA: PaginaPremios = { desde: 1, hasta: 2, total: 2, pagina: 1, paginas: 1 };
const VACIA: PaginaPremios = { desde: 0, hasta: 0, total: 0, pagina: 1, paginas: 1 };

describe("TablaPremios", () => {
  it("h2 'Premios' con ancla y seis columnas en el orden de § 5.6", () => {
    render(<TablaPremios premios={PREMIOS} pagina={UNA_PAGINA} parametros={{}} mensajeVacio="" />);
    const titulo = screen.getByRole("heading", { level: 2, name: msg("sim.titulo_premios") });
    expect(titulo.id).toBe("premios");
    expect(titulo.getAttribute("tabindex")).toBe("-1");
    const tabla = screen.getByRole("table", { name: msg("sim.titulo_premios") });
    expect(
      within(tabla)
        .getAllByRole("columnheader")
        .map((th) => th.textContent),
    ).toEqual([
      msg("sim.col_sorteo"),
      msg("sim.col_fecha"),
      msg("sim.col_modalidad"),
      msg("sim.col_aciertos"),
      msg("sim.col_categoria"),
      msg("sim.col_importe"),
    ]);
  });

  it("el primer dato enlaza al detalle público; modalidad sin traducir; importe en pesos", () => {
    render(<TablaPremios premios={PREMIOS} pagina={UNA_PAGINA} parametros={{}} mensajeVacio="" />);
    const [, primera] = screen.getAllByRole("row");
    const celdas = within(primera!).getAllByRole("cell");
    const enlace = within(celdas[0]!).getByRole("link", {
      name: msg("rot.numero_sorteo", { numero: 3200 }),
    });
    // 16/12/2026: con ?volver= de la consulta (aquí vacía), para volver desde el detalle.
    expect(enlace.getAttribute("href")).toBe("/resultados/3200/?volver=%2Fsimulacion%2F%3F");
    expect(celdas.map((c) => c.textContent)).toEqual([
      msg("rot.numero_sorteo", { numero: 3200 }),
      "12/10/2025",
      "REVANCHA",
      msgCantidad("rot.n_aciertos", 6),
      "Premio Revancha",
      "$ 1.234,56",
    ]);
    expect(celdas[2]?.getAttribute("translate")).toBe("no");
    expect(celdas[5]?.getAttribute("data-tipo")).toBe("cifra");
  });

  it("1 acierto en singular; importe no publicado con el texto de pendiente", () => {
    render(<TablaPremios premios={PREMIOS} pagina={UNA_PAGINA} parametros={{}} mensajeVacio="" />);
    const celdas = within(screen.getAllByRole("row")[2]!).getAllByRole("cell");
    expect(celdas[3]?.textContent).toBe(msg("rot.n_aciertos_uno"));
    expect(celdas[5]?.textContent).toBe(msg("rot.premios_pendientes"));
  });

  it("sin renglones: EmptyState sin_resultados con h3, circle-dashed y sin acción", () => {
    const texto = msgCantidad("sim.sin_premios", 12);
    const { container } = render(
      <TablaPremios premios={[]} pagina={VACIA} parametros={{}} mensajeVacio={texto} />,
    );
    expect(screen.queryByRole("table")).toBeNull();
    const vacio = container.querySelector('[data-estado-vacio="sin_resultados"]') as HTMLElement;
    expect(vacio.getAttribute("data-icono-vacio")).toBe("circle-dashed");
    expect(within(vacio).getByRole("heading", { level: 3 }).textContent).toBe(texto);
    expect(within(vacio).queryByRole("link")).toBeNull();
    expect(screen.queryByText(msg("sim.col_categoria"))).toBeNull();
  });

  it("plural de sim.sin_premios: uno y varios", () => {
    expect(msgCantidad("sim.sin_premios", 1)).toBe(msg("sim.sin_premios_uno"));
    expect(msgCantidad("sim.sin_premios", 2)).toBe(msg("sim.sin_premios", { n: 2 }));
  });

  it("mensajeVacio: sin sorteos, sin premios (con miles) o vacío si hay premios", () => {
    const base = {
      periodo_desde: null,
      periodo_hasta: null,
      premios_por_modalidad: [],
      pendientes_determinacion: 0,
    };
    expect(mensajeVacio({ ...base, sorteos_considerados: 0, total_premios: 0 })).toBe(
      msg("sim.sin_informacion"),
    );
    expect(mensajeVacio({ ...base, sorteos_considerados: 1312, total_premios: 0 })).toBe(
      msg("sim.sin_premios", { n: "1.312" }),
    );
    expect(mensajeVacio({ ...base, sorteos_considerados: 1, total_premios: 0 })).toBe(
      msg("sim.sin_premios_uno"),
    );
    expect(mensajeVacio({ ...base, sorteos_considerados: 9, total_premios: 2 })).toBe("");
  });

  it("en revisión: la insignia 'Información en revisión' debajo de la categoría", () => {
    const enRevision = { ...PREMIOS[0]!, en_revision: true };
    render(
      <TablaPremios
        premios={[enRevision, PREMIOS[1]!]}
        pagina={UNA_PAGINA}
        parametros={{}}
        mensajeVacio=""
      />,
    );
    const [, primera, segunda] = screen.getAllByRole("row");
    const categoria = within(primera!).getAllByRole("cell")[4]!;
    expect(categoria.textContent?.startsWith("Premio Revancha")).toBe(true);
    const insignia = categoria.querySelector("[data-insignia]")!;
    expect(insignia.textContent).toBe(msg("rot.en_revision"));
    expect(insignia.className).toContain("warning");
    expect(within(segunda!).getAllByRole("cell")[4]!.querySelector("[data-insignia]")).toBeNull();
  });
});

describe("TablaPremios con varias páginas ([006] T048, AC-5.1, AC-5.5)", () => {
  const CONSULTA = {
    n1: "42",
    n2: "07",
    n3: "15",
    n4: "03",
    n5: "28",
    n6: "11",
    desde: "2020-01-01",
  };

  it("barra 'Premios 21 a 40 de 45' antes de la tabla y la paginación después, sin filtros", () => {
    const pagina: PaginaPremios = { desde: 21, hasta: 40, total: 45, pagina: 2, paginas: 3 };
    const { container } = render(
      <TablaPremios premios={PREMIOS} pagina={pagina} parametros={CONSULTA} mensajeVacio="" />,
    );
    const seccion = container.querySelector("section") as HTMLElement;
    const estado = within(seccion).getByRole("status");
    expect(estado.textContent).toBe(msg("sim.barra_premios", { desde: 21, hasta: 40, total: 45 }));
    expect(within(seccion).queryByRole("list", { name: msg("filtro.lista") })).toBeNull();
    const nav = within(seccion).getByRole("navigation", { name: msg("pag.nav") });
    const orden = [estado.closest("[data-barra-resultados]")!, screen.getByRole("table"), nav];
    for (let i = 1; i < orden.length; i++) {
      expect(
        orden[i - 1]!.compareDocumentPosition(orden[i]!) & Node.DOCUMENT_POSITION_FOLLOWING,
      ).toBeTruthy();
    }
    expect(nav.querySelector('[aria-current="page"]')?.textContent).toBe("2");
  });

  it("cada enlace de página conserva la consulta y lleva a #premios (enlaces <a> comunes)", () => {
    const pagina: PaginaPremios = { desde: 21, hasta: 40, total: 45, pagina: 2, paginas: 3 };
    render(
      <TablaPremios premios={PREMIOS} pagina={pagina} parametros={CONSULTA} mensajeVacio="" />,
    );
    const nav = screen.getByRole("navigation", { name: msg("pag.nav") });
    const enlaces = within(nav).getAllByRole("link");
    expect(enlaces.length).toBeGreaterThan(0);
    for (const enlace of enlaces) {
      const url = new URL(enlace.getAttribute("href")!, "http://x");
      expect(url.hash).toBe("#premios");
      const { pagina: n, ...resto } = Object.fromEntries(url.searchParams);
      expect(["1", "2", "3"]).toContain(n);
      expect(resto).toEqual(CONSULTA);
    }
  });

  it("con una sola página, la barra 'Premios 1 premio' en singular y sin paginación", () => {
    render(
      <TablaPremios
        premios={[PREMIOS[0]!]}
        pagina={{ desde: 1, hasta: 1, total: 1, pagina: 1, paginas: 1 }}
        parametros={CONSULTA}
        mensajeVacio=""
      />,
    );
    expect(screen.getByRole("status").textContent).toBe(msg("sim.barra_premios_uno"));
    expect(screen.queryByRole("navigation")).toBeNull();
  });
});

describe("volverDetalle (16/12/2026)", () => {
  const consulta = {
    n1: "03",
    n2: "07",
    n3: "11",
    n4: "15",
    n5: "28",
    n6: "42",
    desde: "2020-01-01",
  };
  it("la consulta como en Django (urlencode), con la página desde la segunda", () => {
    const base = "%2Fsimulacion%2F%3Fn1%3D03%26n2%3D07%26n3%3D11%26n4%3D15%26n5%3D28%26n6%3D42";
    expect(volverDetalle(consulta, 1)).toBe(`volver=${base}%26desde%3D2020-01-01`);
    expect(volverDetalle(consulta, 2)).toBe(`volver=${base}%26desde%3D2020-01-01%26pagina%3D2`);
  });
});
