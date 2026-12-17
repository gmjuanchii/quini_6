import { describe, expect, it } from "vitest";

import { LISTADO_SORTEOS, rutaVolver, volverASimulacion } from "./volver";

// [004] R-21, AC-6.7 (T154): los mismos casos que tests/unit/test_ruta_volver.py.
describe("rutaVolver", () => {
  it.each([
    "/administracion/concursos/",
    "/administracion/concursos/?anio=2024&pagina=2",
    "/administracion/concursos/?fecha_desde=2024-03-01&revision=con_errores",
  ])("acepta la dirección del listado %s", (valor) => {
    expect(rutaVolver(valor)).toBe(valor);
  });

  it.each([
    null,
    undefined,
    "",
    "https://otro.sitio/administracion/concursos/",
    "//otro.sitio/administracion/concursos/",
    "/administracion/concursos//otro.sitio",
    "/administracion/permisos/",
    "/administracion/concursos/../permisos/",
    "/administracion/concursos/\\otro",
    "/administracion/concursos/\r\nSet-Cookie: x",
    "javascript:alert(1)",
    "/",
  ])("rechaza %s", (valor) => {
    expect(rutaVolver(valor)).toBe(LISTADO_SORTEOS);
  });
});

// 16/12/2026: los mismos casos que tests/unit/test_ruta_volver.py (volver_a_simulacion).
const SIM = "/simulacion/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=45";
const COMBINACION = [4, 8, 13, 22, 32, 45];

describe("volverASimulacion", () => {
  it.each([
    [SIM, COMBINACION],
    [`${SIM}&desde=2020-01-01&pagina=2`, COMBINACION],
    ["/simulacion/?n1=45&n2=4&n3=8&n4=13&n5=22&n6=32", [45, 4, 8, 13, 22, 32]],
  ])("acepta %s", (valor, numeros) => {
    expect(volverASimulacion(valor)).toEqual({ ruta: valor, numeros });
  });

  it.each([
    null,
    "",
    "/simulacion/",
    "/simulacion/?n1=04&n2=04&n3=13&n4=22&n5=32&n6=45",
    "/simulacion/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=99",
    `${SIM}&desde=2021-01-01&hasta=2020-01-01`,
    "/estadisticas/?n1=04&n2=08&n3=13&n4=22&n5=32&n6=45",
    `//otro.sitio${SIM}`,
    `https://otro.sitio${SIM}`,
    `${SIM}\r\nSet-Cookie: x`,
  ])("rechaza %s", (valor) => {
    expect(volverASimulacion(valor)).toBeNull();
  });
});
