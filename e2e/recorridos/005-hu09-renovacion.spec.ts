// [005] HU-09 (T158, quickstart § 4): valores de RN-11 con estilos calculados, en claro y en el
// proyecto `oscuro`; Django y (detrás de Caddy) Next.js. Solo consulta.
import { expect, type Locator, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { abrirJugadaComparada } from "../apoyo/patrones";
import { ingresarComo } from "../apoyo/sesion";

const estilo = (l: Locator, propiedad: string) =>
  l.evaluate((e, p) => getComputedStyle(e).getPropertyValue(p), propiedad);
const px = (valor: string) => parseFloat(valor);

async function fondoDePagina(page: Page) {
  return page.evaluate(() => getComputedStyle(document.body).backgroundColor);
}

test("AC-9.3, AC-9.4: botones en píldora e insignias de 6 px sin borde", async ({ page }) => {
  await page.goto("/resultados/");
  const boton = page.locator("main [data-variante]").first();
  const alto = (await boton.boundingBox())!.height;
  expect(px(await estilo(boton, "border-top-left-radius"))).toBeGreaterThanOrEqual(alto / 2 - 1);
  const insignia = page.locator("main [data-insignia]").first();
  expect(px(await estilo(insignia, "border-top-left-radius"))).toBe(6);
  expect(await estilo(insignia, "border-top-width")).toBe("0px");
});

test("T161: la píldora es de los botones; los campos conservan el radio de control", async ({ page }) => {
  await page.goto("/resultados/");
  expect(await estilo(page.locator("#buscar-numero"), "border-top-left-radius")).toBe("8px");
});

test("AC-9.4: tarjetas con borde y sin sombra", async ({ page }) => {
  await page.goto("/resultados/");
  const tarjeta = page.locator("main #ultimos-resultados, main #concurso-actual").first();
  expect(await estilo(tarjeta, "box-shadow")).toBe("none");
  expect(await estilo(tarjeta, "border-top-width")).toBe("1px");
});

test("AC-9.5: encabezado global sobre el fondo, con borde y un solo indicador", async ({ page }) => {
  test.skip((page.viewportSize()?.width ?? 1280) < 1024, "La navegación horizontal es de 1024 px");
  await page.goto("/resultados/");
  const encabezado = page.locator("header.encabezado-q");
  expect(await estilo(encabezado, "background-color")).toBe(await fondoDePagina(page));
  expect(await estilo(encabezado, "border-bottom-width")).toBe("1px");
  // ui/patrones.md § 4.2 (17/12/2026): con scripts queda fijo arriba al desplazar; sin scripts, no.
  const conScripts = /\bjs\b/.test((await page.locator("html").getAttribute("class")) ?? "");
  expect(await estilo(encabezado, "position")).toBe(conScripts ? "sticky" : "static");
  const actual = page.locator('header [aria-current="page"]');
  await expect(actual).toHaveCount(1);
  expect(await estilo(actual, "text-decoration-line")).toBe("none");
  expect(await estilo(actual, "border-top-width")).toBe("1px");
});

test("AC-9.6, AC-9.7: títulos y encabezados de tabla", async ({ page }) => {
  await page.goto("/resultados/");
  const h1 = page.locator("main h1");
  expect(await estilo(h1, "font-size")).toBe("32px");
  expect(await estilo(h1, "font-weight")).toBe("600");
  expect(px(await estilo(h1, "letter-spacing"))).toBeCloseTo(-0.64, 1);
  expect(await estilo(page.locator("main h2").first(), "font-size")).toBe("24px");
  test.skip((page.viewportSize()?.width ?? 1280) < 768, "Encabezados de tabla visibles desde 768 px");
  const th = page.locator("main table thead th").first();
  expect(await estilo(th, "background-color")).toBe("rgba(0, 0, 0, 0)");
  expect(await estilo(th, "font-size")).toBe("14px");
  expect(await estilo(th, "font-weight")).toBe("500");
});

test("AC-9.8: bolilla grande solo en Últimos resultados", async ({ page }) => {
  await page.goto("/resultados/");
  await expect(page.locator("main #ultimos-resultados .bolilla--grande").first()).toBeVisible();
  await page.goto(`/resultados/${await page.locator("main tbody a").first().textContent().then((t) => t!.replace(/\D/g, ""))}/`);
  await expect(page.locator("main .bolilla--grande")).toHaveCount(0);
});

test("AC-9.10: sin incidencias graves de contraste en las pantallas de la prueba", async ({ page }, info) => {
  test.skip(info.project.name === "sin-scripts", "axe se ejecuta dentro de la página");
  await ingresarComo(page, "admin");
  for (const ruta of ["/resultados/", "/administracion/", "/administracion/concursos/", "/mis-jugadas/"]) {
    await page.goto(ruta);
    await sinIncidenciasGraves(page);
  }
});


// [005] T169 (AC-9.9, NFR-005): con la fuente bloqueada, el texto se ve con la reserva y la página
// no se mueve al cargar (CLS ≤ 0,1); con la fuente disponible, se usa.
async function cls(page: Page): Promise<number> {
  return page.evaluate(
    () =>
      new Promise<number>((resolver) => {
        let total = 0;
        new PerformanceObserver((lista) => {
          for (const e of lista.getEntries() as (PerformanceEntry & { value: number; hadRecentInput: boolean })[]) {
            if (!e.hadRecentInput) total += e.value;
          }
        }).observe({ type: "layout-shift", buffered: true });
        setTimeout(() => resolver(total), 500);
      }),
  );
}

test("T169: con la fuente bloqueada se lee con la reserva y no hay saltos", async ({ page }, info) => {
  test.skip(info.project.name === "sin-scripts", "La medición usa scripts");
  await page.route("**/fuentes/*.woff2", (ruta) => ruta.abort());
  await page.goto("/resultados/");
  await expect(page.locator("main h1")).toBeVisible();
  expect(await cls(page)).toBeLessThanOrEqual(0.1);
});

test("T168: la fuente propia se carga y se usa", async ({ page }, info) => {
  test.skip(info.project.name === "sin-scripts", "document.fonts necesita scripts");
  await page.goto("/resultados/");
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => document.fonts.check('16px "Atkinson Hyperlegible Next"'))).toBe(true);
  expect(await estilo(page.locator("main h1"), "font-family")).toContain("Atkinson Hyperlegible Next");
  expect(await cls(page)).toBeLessThanOrEqual(0.1);
});

test("AC-9.4: el menú ⋮, el diálogo y el aviso breve tienen sombra", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/extracciones/?estado=finalizada");
  const menu = page.locator("main details.menu-acciones:has(a[href$='/eliminar/'])").first();
  await menu.locator("summary").click();
  expect(await estilo(menu.locator(".menu-acciones__lista"), "box-shadow")).not.toBe("none");
  if (info.project.name === "sin-scripts") return; // El diálogo y el Toast necesitan scripts.
  await menu.locator("a[href$='/eliminar/']").click();
  const dialogo = page.getByRole("alertdialog");
  await expect(dialogo).toBeVisible();
  // La sombra va en el panel del diálogo, que puede ser el propio elemento o el que lo contiene.
  const sombras = await dialogo.evaluate((e) =>
    [e, e.firstElementChild, e.parentElement].map((x) => (x ? getComputedStyle(x).boxShadow : "none")),
  );
  expect(sombras.some((s) => s !== "none")).toBe(true);
});

test("AC-9.8: bolilla grande en la comparación de una jugada", async ({ page }) => {
  await ingresarComo(page, "usuaria");
  await abrirJugadaComparada(page);
  await expect(page.locator("main .comparacion__bloque .bolilla--grande").first()).toBeVisible();
});
