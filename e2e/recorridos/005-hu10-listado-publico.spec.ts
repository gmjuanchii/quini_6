// [005] HU-10 (T140, quickstart § 4): "Todos los sorteos" en páginas de 20, sin sesión, con la página
// en la dirección y enlaces que vuelven al título del listado. Django y (detrás de Caddy) Next.js.
import { expect, type Page, test } from "@playwright/test";

import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";

/** Total que informa el listado: otros guiones de la misma corrida publican sorteos. */
async function totalPublico(page: Page): Promise<number> {
  const texto = await page.locator("main [data-barra-resultados] [role=status]").innerText();
  const total = Number(texto.match(/([\d.]+)\s*$/)![1].replace(/\./g, ""));
  expect(total).toBeGreaterThan(40);
  return total;
}

test("AC-10.1: la página 2 vuelve al título del listado", async ({ page }) => {
  await page.goto("/resultados/");
  const total = await totalPublico(page);
  await expect(page.locator("main [data-barra-resultados] [role=status]")).toHaveText(
    msg("res.rango", { desde: 1, hasta: 20, total }),
  );
  // A 360 px solo se ven la primera, la actual y la última: "Siguiente" lleva a la 2 en los dos anchos.
  await page.locator("main [data-paginacion]").getByRole("link", { name: msg("pag.siguiente") }).click();
  await expect(page).toHaveURL(/\?pagina=2#todos-los-sorteos$/);
  await expect(page.locator("main [data-barra-resultados] [role=status]")).toHaveText(
    msg("res.rango", { desde: 21, hasta: 40, total }),
  );
  const titulo = (await page.locator("#todos-los-sorteos").boundingBox())!;
  expect(titulo.y).toBeLessThan(page.viewportSize()!.height);
  await sinDesplazamientoHorizontal(page);
});

test("AC-10.2: recargar y volver muestran la misma página", async ({ page }) => {
  await page.goto("/resultados/?pagina=3");
  await page.reload();
  await expect(page.locator("main [aria-current=page]").last()).toHaveText("3");
  await page.goto("/resultados/?pagina=4");
  await page.goBack();
  await expect(page).toHaveURL(/pagina=3/);
});

test("AC-10.3: una página mayor que la última muestra la última, sin redirigir", async ({ page }) => {
  await page.goto("/resultados/?pagina=99");
  await expect(page).toHaveURL(/pagina=99/);
  const paginas = Math.ceil((await totalPublico(page)) / 20);
  await expect(page.locator("main [data-paginacion]")).toContainText(
    msg("pag.pagina", { n: paginas, m: paginas }),
  );
});

test("AC-10.4: el último sorteo y la búsqueda no cambian entre páginas", async ({ page }) => {
  await page.goto("/resultados/?pagina=2");
  await expect(page.locator("main #ultimos-resultados, main #concurso-actual").first()).toBeVisible();
  await expect(page.locator("main #titulo-buscar")).toBeVisible();
});

test("AC-10.1: después de cambiar de página, la siguiente Tab entra en el listado", async ({ page }) => {
  await page.goto("/resultados/");
  await page.locator("main [data-paginacion]").getByRole("link", { name: msg("pag.siguiente") }).click();
  await expect(page).toHaveURL(/\?pagina=2#todos-los-sorteos$/);
  await expect(page.locator("main [data-barra-resultados] [role=status]")).toContainText("21");
  await page.keyboard.press("Tab");
  // El primer elemento enfocable posterior al título, no el principio de la página.
  const primero = page.locator("main tbody a").first();
  await expect(primero).toBeFocused();
});
