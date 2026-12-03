// [005] HU-11 (T149, quickstart § 4): la entrada de Administración dice qué necesita atención
// (ui/patrones.md § 5.4). Django y (detrás de Caddy) Next.js; también sin scripts. Solo consulta.
import { expect, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_005 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { ingresarComo } from "../apoyo/sesion";

const cantidad = (clave: string, n: number) => msg(n === 1 ? `${clave}_uno` : clave, { n });

test("AC-11.1, AC-11.5: cada cantidad lleva al listado filtrado", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/");
  const dato = page.locator('main [data-dato-estado="sorteos"]');
  // Otros guiones de la misma corrida cargan sorteos: al menos los de preparar_e2e.
  const listos = Number((await dato.innerText()).match(/\d+/)![0]);
  expect(listos).toBeGreaterThanOrEqual(DATOS_005.listos);
  await expect(dato).toContainText(cantidad("adm.estado_listos", listos));
  await expect(dato).toContainText(cantidad("adm.estado_errores", DATOS_005.conErrores));
  await expect(page.locator('main [data-dato-estado="permisos"]')).toContainText(/administradoras?/);
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
  // AC-11.2: el enlace abre el listado filtrado con el mismo total.
  await dato.getByRole("link", { name: cantidad("adm.estado_ver_listos", listos) }).click();
  await expect(page).toHaveURL(/\/administracion\/concursos\/\?revision=listo$/);
  await expect(page.locator("main [data-barra-resultados] [role=status]")).toContainText(
    String(listos),
  );
});

test("AC-11.3: la tarjeta sigue abriendo su opción", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/");
  await page.getByRole("link", { name: msg("adm.opcion_permisos"), exact: true }).click();
  await expect(page).toHaveURL(/\/administracion\/permisos\/$/);
});

test("UX-ACC-05: las tarjetas miden lo mismo a 1280 px y van en una columna a 360 px", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/");
  const cajas = await page.locator("main [data-opciones-administracion] > li > *").evaluateAll((es) =>
    es.map((e) => e.getBoundingClientRect()).map((r) => ({ x: r.x, y: r.y, ancho: r.width, alto: r.height })),
  );
  expect(cajas).toHaveLength(2);
  const [a, b] = cajas;
  expect(Math.abs(a.ancho - b.ancho)).toBeLessThanOrEqual(1);
  if ((page.viewportSize()?.width ?? 1280) < 640) {
    expect(b.x).toBeCloseTo(a.x, 0);
    expect(b.y).toBeGreaterThanOrEqual(a.y + a.alto);
  } else {
    expect(b.y).toBeCloseTo(a.y, 0);
    expect(Math.abs(a.alto - b.alto)).toBeLessThanOrEqual(1);
  }
});
