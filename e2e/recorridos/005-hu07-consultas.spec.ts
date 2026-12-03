// [005] HU-07 (T119, quickstart § 4): Resultados y Estadísticas con su composición propia
// (ui/patrones.md § 5.1 y § 5.2), contra Django y (detrás de Caddy) Next.js. Solo consulta.
import { expect, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";

test("AC-7.1, AC-7.6: orden de Resultados y un botón con nombre propio por campo", async ({ page }) => {
  await page.goto("/resultados/");
  const main = page.locator("main");
  const y = async (sel: string) => (await main.locator(sel).first().boundingBox())!.y;
  const ultimos = await y("#ultimos-resultados");
  const buscar = await y("#titulo-buscar");
  const todos = await y("#todos-los-sorteos");
  expect(ultimos).toBeLessThan(buscar);
  // El próximo sorteo, aparte y después del último publicado; ningún bloque pegado al anterior.
  const proximo = (await main.locator("#concurso-actual").boundingBox())!;
  const publicado = (await main.locator("#ultimos-resultados").boundingBox())!;
  expect(Math.round(proximo.y - (publicado.y + publicado.height))).toBe(24);
  expect(buscar).toBeLessThan(todos);
  await expect(main.getByRole("button", { name: msg("rot.boton_buscar_numero") })).toBeVisible();
  await expect(main.getByRole("button", { name: msg("rot.boton_buscar_fecha") })).toBeVisible();
  expect(await principalesVisibles(page)).toBe(0);
  await sinDesplazamientoHorizontal(page);
});

test("AC-7.2: buscar un número inexistente nombra lo buscado, sin vocabulario de filtro", async ({ page }, info) => {
  await page.goto("/resultados/");
  await page.getByLabel(msg("rot.numero_de_sorteo"), { exact: true }).fill("9999");
  await page.getByRole("button", { name: msg("rot.boton_buscar_numero") }).click();
  const vacio = page.locator("main [data-estado-vacio]");
  await expect(vacio).toContainText(msg("busqueda.sin_sorteo", { N: 9999 }));
  await expect(vacio.getByRole("link", { name: msg("busqueda.ver_todos") })).toHaveAttribute("href", "/resultados/");
  expect((await vacio.innerText()).toLowerCase()).not.toContain("filtro");
  // El bloque de búsqueda sigue arriba del resultado.
  const buscar = (await page.locator("main #titulo-buscar").boundingBox())!.y;
  expect(buscar).toBeLessThan((await vacio.boundingBox())!.y);
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
});

test("AC-7.3: el período se aplica con su propio botón", async ({ page }) => {
  await page.goto("/estadisticas/");
  const grupo = page.locator("main [data-grupo-periodo]");
  await expect(grupo.getByRole("button", { name: msg("est.aplicar"), exact: true })).toBeVisible();
  await expect(page.locator("main [data-consultar-numero]").getByRole("button", { name: msg("rot.consultar") })).toBeVisible();
  await grupo.getByLabel(msg("rot.desde")).fill("2022-06-01");
  await grupo.getByLabel(msg("rot.hasta")).fill("2022-06-10");
  await grupo.getByRole("button", { name: msg("est.aplicar"), exact: true }).click();
  await expect(page).toHaveURL(/desde=/);
});

test("AC-7.4: tabla compacta y la fila del número consultado resaltada", async ({ page }) => {
  test.skip((page.viewportSize()?.width ?? 1280) < 1280, "Ancho de escritorio");
  await page.goto("/estadisticas/?numero=07");
  const tabla = page.locator("main [data-tabla-frecuencias]");
  expect((await tabla.boundingBox())!.width).toBeLessThanOrEqual(32 * 16 + 1);
  const fila = tabla.locator('tr[aria-current="true"]');
  await expect(fila).toHaveCount(1);
  await expect(fila).toHaveAttribute("id", "frecuencia-07");
});

test("AC-7.5: a 360 px el gráfico es horizontal y sus rótulos se leen", async ({ page }) => {
  test.skip((page.viewportSize()?.width ?? 1280) >= 768, "Solo en el teléfono");
  await page.goto("/estadisticas/");
  await expect(page.locator('main svg[data-orientacion="horizontal"]')).toBeVisible();
  await expect(page.locator('main svg[data-orientacion="vertical"]')).toBeHidden();
  const tamano = await page
    .locator('main svg[data-orientacion="horizontal"] text')
    .first()
    .evaluate((t) => parseFloat(getComputedStyle(t).fontSize));
  expect(tamano).toBeGreaterThanOrEqual(12);
  await expect(page.locator("main [data-tabla-frecuencias]")).toBeVisible();
  await sinDesplazamientoHorizontal(page);
});
