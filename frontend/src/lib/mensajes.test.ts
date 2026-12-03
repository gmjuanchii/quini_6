// [003] R-13: el catálogo de Next.js es el mismo de Django (contratos/mensajes.json).
import { describe, expect, it } from "vitest";

import catalogo from "@contratos/mensajes.json";

import { esClaveMensaje, msg, msgCantidad } from "./mensajes";

describe("msg", () => {
  it("completa variables como mensaje() de Django", () => {
    expect(msg("jugada.faltan", { n: 2 })).toBe("Faltan 2 números");
    expect(msg("pag.pagina", { n: 1, m: 15 })).toBe("Página 1 de 15"); // [005] T134
    expect(msg("nav.menu")).toBe("Menú");
  });

  it("una variable faltante es un error de programación", () => {
    expect(() => msg("jugada.faltan", {})).toThrow();
  });

  it("reconoce las claves del catálogo", () => {
    expect(esClaveMensaje("nav.salir")).toBe(true);
    expect(esClaveMensaje("no.existe")).toBe(false);
  });
});

// [005] R-03, FR-004, AC-1.4: la misma elección de singular y plural que mensaje_cantidad() de Django.
describe("msgCantidad", () => {
  it("con 1 usa la gemela _uno; con 0 y con 2, la clave base", () => {
    expect(msgCantidad("eliminar.jugadas", 1)).toBe("Se elimina 1 jugada de usuarios");
    expect(msgCantidad("eliminar.jugadas", 0)).toBe("Se eliminan 0 jugadas de usuarios");
    expect(msgCantidad("eliminar.jugadas", 2)).toBe("Se eliminan 2 jugadas de usuarios");
  });

  it("sin gemela usa siempre la clave base", () => {
    expect(msgCantidad("pag.pagina", 1, { m: 1 })).toBe("Página 1 de 1");
  });

  it("un valor explícito de n manda sobre la cantidad", () => {
    expect(msgCantidad("ext.avance", 1, { n: 0, m: 1 })).toBe("0 de 1 sorteo procesado");
  });

  it("da lo mismo que el catálogo de Django para cada gemela de contracts/mensajes.md § 2", () => {
    const textos = catalogo as Record<string, string>;
    const gemelas = Object.keys(textos).filter((c) => c.endsWith("_uno"));
    expect(gemelas.length).toBeGreaterThan(20);
    for (const gemela of gemelas) {
      const base = gemela.slice(0, -"_uno".length) as Parameters<typeof msgCantidad>[0];
      const variables = Object.fromEntries(
        [...(textos[gemela] ?? "").matchAll(/\{(\w+)\}/g)].map(([, nombre]) => [nombre, "x"]),
      );
      expect(msgCantidad(base, 1, variables)).toBe(
        msg(gemela as Parameters<typeof msg>[0], variables),
      );
    }
  });
});
