// [005] HU-07 (T119, quickstart § 4): Resultados y Estadísticas con su composición propia
// (ui/patrones.md § 5.1 y § 5.2), contra Django y (detrás de Caddy) Next.js. Solo consulta.
import { expect, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";

test("Resultados: el último sorteo por un lado y los anteriores por otro", async ({ page }) => {
  await page.goto("/resultados/");
  const ultimo = page.locator("main #ultimos-resultados");
  const anteriores = page.locator("main #lista-anteriores");
  await expect(ultimo).toBeVisible();
  if ((page.viewportSize()?.width ?? 1280) < 1120) {
    await expect(anteriores).toBeHidden();
    await page.locator(".selector-zona label").last().click();
    await expect(ultimo).toBeHidden();
  }
  await expect(anteriores).toBeVisible();
  expect(await principalesVisibles(page)).toBe(0);
  await sinDesplazamientoHorizontal(page);
});

test("Resultados: buscar un número inexistente nombra lo buscado", async ({ page }, info) => {
  await page.goto("/resultados/");
  if ((page.viewportSize()?.width ?? 1280) < 1120) await page.locator(".selector-zona label").last().click();
  await page.getByLabel(msg("res.buscar")).fill("9999");
  await page.keyboard.press("Enter");
  const vacio = page.locator("main [data-estado-vacio]");
  await expect(vacio).toContainText(msg("busqueda.sin_sorteo", { N: 9999 }));
  expect((await vacio.innerText()).toLowerCase()).not.toContain("filtro");
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
});

test("Resultados: 'Mis 6 números' se pintan donde salieron", async ({ page }, info) => {
  test.skip(info.project.name === "sin-scripts", "Pinta con scripts");
  await page.goto("/resultados/");
  const salidos = page.locator("#modalidad-primer-sorteo [data-n]");
  const numeros = await salidos.evaluateAll((lis) => lis.map((li) => li.getAttribute("data-n")!));
  for (const [i, n] of numeros.entries()) {
    await page.getByLabel(msg("res.mi_numero", { posicion: i + 1 })).fill(n);
  }
  const fondo = (i: number) => salidos.nth(i).evaluate((li) => getComputedStyle(li).backgroundColor);
  const pintado = await fondo(0);
  await page.getByRole("button", { name: msg("res.borrar") }).click();
  await expect.poll(() => fondo(0)).not.toBe(pintado);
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
