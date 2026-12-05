// Resultados (prototipo/interface-design): "Sorteos anteriores" de a 8, con "Mostrar más sorteos".
import { expect, test } from "@playwright/test";

import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";

test.beforeEach(async ({ page }) => {
  await page.goto("/resultados/");
  if ((page.viewportSize()?.width ?? 1280) < 1120) await page.locator(".selector-zona label").last().click();
});

test("'Mostrar más sorteos' sigue la lista (sin scripts, en otra página)", async ({ page }, info) => {
  const sorteos = page.locator("main details.sorteo");
  await expect(sorteos).toHaveCount(8);
  await page.getByRole("button", { name: msg("res.mostrar_mas") }).click();
  if (info.project.name === "sin-scripts") await expect(page).toHaveURL(/pagina=2/);
  else await expect(sorteos).toHaveCount(16);
  await sinDesplazamientoHorizontal(page);
});

test("cada sorteo se abre en el lugar y lleva a sus premios", async ({ page }) => {
  const primero = page.locator("main details.sorteo").first();
  await primero.locator("summary").click();
  await primero.getByRole("link").click();
  await expect(page).toHaveURL(/\/resultados\/\d+\/$/);
  await sinDesplazamientoHorizontal(page);
});

test("una página mayor que la última no redirige", async ({ page }) => {
  await page.goto("/resultados/?pagina=99");
  await expect(page).toHaveURL(/pagina=99/);
  await expect(page.locator("main details.sorteo").first()).toBeVisible();
});
