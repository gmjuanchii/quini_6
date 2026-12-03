// [005] AC-6.2, RN-01, T103: en el panel del sorteo, el paso siguiente es el principal del bloque
// solo si la API dice que está listo para avanzar (contracts/api.md § 2.5); "Editar" es secundario.
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { msg } from "@/lib/mensajes";

import { AccionesBloque } from "./acciones-bloque";
import type { BloqueAdmin } from "./comunes";

afterEach(cleanup);

function bloque(cambios: Partial<BloqueAdmin>): BloqueAdmin {
  return {
    bloque: "numeros",
    nombre: "Números",
    estado: { codigo: "BORRADOR", texto: "Borrador", clase: "" },
    en_revision: false,
    motivo_revision: "",
    correccion_en_preparacion: false,
    vigente: null,
    trabajo: {
      estado: "BORRADOR",
      es_correccion: false,
      actualizada_en: "2026-11-30T10:00:00-03:00",
      numeros: [],
      motivo_observacion: "",
    },
    acciones: ["editar", "publicar", "observar"],
    listo_para_avanzar: true,
    ...cambios,
  } as BloqueAdmin;
}

const URL = "/administracion/concursos/3319/primer-sorteo/numeros";

describe("AccionesBloque", () => {
  it.each([
    [true, "principal"],
    [false, "secundario"],
  ] as const)("listo_para_avanzar=%s → el paso siguiente es %s", (listo, variante) => {
    render(<AccionesBloque b={bloque({ listo_para_avanzar: listo })} url={URL} />);
    const publicar = screen.getByRole("link", { name: msg("rot.adm_revisar_publicar") });
    expect(publicar.getAttribute("data-variante")).toBe(variante);
    expect(publicar.getAttribute("href")).toBe(`${URL}/publicar/`);
    expect(
      screen.getByRole("link", { name: msg("rot.editar") }).getAttribute("data-variante"),
    ).toBe("secundario");
  });

  it("una corrección se publica con su propio texto", () => {
    const b = bloque({});
    render(
      <AccionesBloque b={{ ...b, trabajo: { ...b.trabajo!, es_correccion: true } }} url={URL} />,
    );
    expect(screen.getByRole("link", { name: msg("rot.adm_publicar_correccion") })).toBeTruthy();
  });

  it("sin trabajo no hay paso siguiente ni principal", () => {
    const { container } = render(
      <AccionesBloque
        b={bloque({ trabajo: null, acciones: ["cargar"], listo_para_avanzar: false })}
        url={URL}
      />,
    );
    expect(container.querySelector('[data-variante="principal"]')).toBeNull();
    expect(screen.getByRole("link", { name: msg("rot.adm_cargar") })).toBeTruthy();
  });
});
