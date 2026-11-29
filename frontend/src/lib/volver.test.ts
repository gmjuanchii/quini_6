import { describe, expect, it } from "vitest";

import { LISTADO_SORTEOS, rutaVolver } from "./volver";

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
