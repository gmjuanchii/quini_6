// [005] HU-02 (T035, quickstart § 4): reglas base del sistema en las dos interfaces.
import { expect, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_005 } from "../apoyo/datos";
import { msg } from "../apoyo/mensajes";
import { compararConDjango } from "../apoyo/paridad";
import { ingresarComo } from "../apoyo/sesion";

test("AC-2.4: en una página corta, el pie queda al final de la ventana", async ({ page }, info) => {
  test.skip(info.project.name !== "escritorio", "Una ventana alta en escritorio");
  await page.setViewportSize({ width: 1280, height: 1400 });
  await ingresarComo(page, "admin", `/administracion/concursos/${DATOS_005.sorteos.sinResultados}/historial/`);
  const pie = await page.locator("body > footer").boundingBox();
  expect(pie).toBeTruthy();
  expect(Math.round(pie!.y + pie!.height)).toBe(1400);
  await compararConDjango(page, `/administracion/concursos/${DATOS_005.sorteos.sinResultados}/historial/`);
});

test("AC-2.5: el espacio superior e inferior de una tarjeta es el mismo", async ({ page }) => {
  await page.goto("/resultados/");
  const medidas = await page.evaluate(() => {
    const tarjeta = document.querySelector("main .rounded-card");
    if (!tarjeta) return null;
    const caja = tarjeta.getBoundingClientRect();
    const primero = tarjeta.firstElementChild!.getBoundingClientRect();
    const ultimo = tarjeta.lastElementChild!.getBoundingClientRect();
    return { arriba: primero.top - caja.top, abajo: caja.bottom - ultimo.bottom };
  });
  expect(medidas).toBeTruthy();
  expect(Math.abs(medidas!.arriba - medidas!.abajo)).toBeLessThanOrEqual(1);
});

test("AC-2.6: los títulos equilibran sus líneas; touch-action y autocomplete de la búsqueda", async ({ page }) => {
  await page.goto("/resultados/");
  const estilos = await page.evaluate(() => ({
    h1: getComputedStyle(document.querySelector("main h1")!).textWrap,
    html: getComputedStyle(document.documentElement).touchAction,
  }));
  expect(estilos.h1).toBe("balance");
  expect(estilos.html).toBe("manipulation");
  await expect(page.locator("#buscar-numero")).toHaveAttribute("autocomplete", "off");
});

test("AC-2.7: la barra del navegador toma el fondo del tema", async ({ page, context }) => {
  await page.goto("/resultados/");
  await expect(page.locator('meta[name="theme-color"]')).toHaveCount(2); // según el dispositivo
  await expect(page.locator('meta[name="theme-color"][media="(prefers-color-scheme: dark)"]')).toHaveCount(1);
  const url = new URL(page.url());
  await context.addCookies([{ name: "quini6_tema", value: "oscuro", domain: url.hostname, path: "/" }]);
  await page.reload();
  const metas = page.locator('meta[name="theme-color"]');
  await expect(metas).toHaveCount(1);
  const fondo = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
  const color = await metas.getAttribute("content");
  const rgb = (hex: string) =>
    `rgb(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(", ")})`;
  expect(rgb(color!)).toBe(fondo);
});

test("AC-2.8: el marcador de carga aparece solo al navegar con scripts en la interfaz nueva", async ({ page }, info) => {
  const directo = await page.request.get("/administracion/concursos/", { maxRedirects: 0 });
  expect((await directo.text()).includes(msg("gral.cargando") + "</span></div>")).toBe(false);
  await ingresarComo(page, "admin", "/administracion/");
  if (info.project.name === "sin-scripts") {
    await page.goto("/administracion/concursos/");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.locator("[data-cargando]")).toHaveCount(0);
    return;
  }
  test.skip(page.url().includes(":8001") || !process.env.E2E_CONVIVENCIA, "Solo la interfaz nueva");
  await page.route("**/api/v1/admin/sorteos/**", async (ruta) => {
    await new Promise((r) => setTimeout(r, 1500));
    await ruta.continue();
  });
  await page.getByRole("link", { name: msg("adm.opcion_sorteos") }).click();
  await expect(page.getByRole("status").filter({ hasText: msg("gral.cargando") })).toBeVisible();
  await expect(page.getByRole("heading", { level: 1, name: msg("adm.opcion_sorteos") })).toBeVisible();
  await expect(page.locator("[data-cargando]")).toHaveCount(0);
});

test("AC-1.5 se conserva: un sorteo inexistente sigue respondiendo 404 con su página", async ({ page }, info) => {
  const respuesta = await page.goto("/resultados/1/");
  expect(respuesta?.status()).toBe(404);
  await expect(page.getByRole("heading", { level: 1, name: msg("gral.titulo_pagina_inexistente") })).toBeVisible();
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
});
