// [005] HU-05 (T089, quickstart § 4): patrón Listado con filtros (ui/patrones.md § 3.1) contra
// Django y (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Solo consulta: no publica ni elimina nada.
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { objetivosMinimos, principalesVisibles } from "../apoyo/patrones";
import { ingresarComo } from "../apoyo/sesion";

const LISTADO = "/administracion/concursos/";
/** [004] D-24: el listado muestra por defecto solo los no publicados; esta dirección, todos. */
const TODOS = `${LISTADO}?estado=todos`;
const EXTRACCIONES = "/administracion/extracciones/";

const angosto = (page: Page) => (page.viewportSize()?.width ?? 1280) < 768;

/** A 360 px los filtros están plegados en "Filtros (n)" (RN-03): se despliegan para usarlos. */
async function abrirFiltros(page: Page) {
  const filtros = page.locator("main details[data-filtros]");
  // En escritorio están siempre desplegados y el botón no se ve (RN-03).
  const boton = filtros.locator("summary");
  if ((await boton.isVisible()) && !(await filtros.evaluate((e) => (e as HTMLDetailsElement).open))) {
    await boton.click();
  }
  return filtros;
}

function barra(page: Page) {
  return page.locator("main [data-barra-resultados]");
}

function aplicados(page: Page) {
  return barra(page).getByRole("list", { name: msg("filtro.lista") }).getByRole("link");
}

test.beforeEach(async ({ page }) => {
  await ingresarComo(page, "admin");
});

test("AC-5.1, AC-5.4: sin principal; las acciones de la página y la masiva son secundarias", async ({ page }) => {
  await page.goto(LISTADO);
  expect(await principalesVisibles(page)).toBe(0);
  for (const texto of [msg("adm.extraer"), msg("admin.crear")]) {
    await expect(page.locator("main [data-encabezado-pagina]").getByRole("link", { name: texto })).toHaveAttribute(
      "data-variante",
      "secundario",
    );
  }
  const masiva = barra(page).getByRole("button", { name: /^Publicar (los \d+ sorteos|el sorteo) filtrados?$/ });
  await expect(masiva).toHaveAttribute("data-variante", "secundario");
  await sinDesplazamientoHorizontal(page);
  if (angosto(page)) await objetivosMinimos(page);
});

test("AC-5.2, AC-5.3: filtrar por dos criterios y quitar uno solo", async ({ page }, info) => {
  await page.goto(LISTADO);
  const filtros = await abrirFiltros(page);
  await expect(filtros.locator("legend")).toHaveText([
    msg("filtros.grupo_sorteo"),
    msg("filtros.grupo_fecha"),
    msg("filtros.grupo_situacion"),
  ]);
  const anio = filtros.getByLabel(msg("listado.anio"));
  const valorAnio = await anio.locator("option").nth(1).getAttribute("value");
  await anio.selectOption(valorAnio!);
  await filtros.getByLabel(msg("listado.estado")).selectOption("incompleto");
  // Nada se aplica hasta "Aplicar filtros" (UX-FIL-04).
  await expect(page).toHaveURL(new RegExp(`${LISTADO}$`));
  await filtros.getByRole("button", { name: msg("listado.aplicar") }).click();
  await expect(page).toHaveURL(/anio=/);
  await expect(aplicados(page)).toHaveCount(2);
  await expect(page.locator("main details[data-filtros] summary")).toHaveText(msg("listado.filtros_n", { n: 2 }));
  // Quitar solo el año: queda el estado y la dirección cambia.
  await aplicados(page).filter({ hasText: `${msg("listado.anio")}:` }).click();
  await expect(page).not.toHaveURL(/anio=/);
  await expect(page).toHaveURL(/estado=/);
  await expect(aplicados(page)).toHaveCount(1);
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
});

test("[004] D-24: por defecto solo los no publicados; \"Quitar filtros\" muestra todos", async ({ page }) => {
  await page.goto(LISTADO);
  const porDefecto = `${msg("listado.estado")}: ${msg("listado.no_publicados")}`;
  await expect(aplicados(page)).toHaveCount(1);
  await expect(aplicados(page).first()).toContainText(porDefecto);
  await expect((await abrirFiltros(page)).getByLabel(msg("listado.estado"))).toHaveValue("");
  const total = await barra(page).getByRole("status").innerText();
  await barra(page).getByRole("link", { name: msg("listado.quitar") }).click();
  await expect(page).toHaveURL(/estado=todos/);
  await expect(aplicados(page)).toHaveCount(0);
  await expect(barra(page).getByRole("status")).not.toHaveText(total);
  await expect((await abrirFiltros(page)).getByLabel(msg("listado.estado"))).toHaveValue("todos");
});

test("AC-5.5, AC-5.6: resumen de una línea con su tono y el número como enlace", async ({ page }) => {
  await page.goto(LISTADO);
  const resumenes = page.locator("main [data-resumen-modalidades]");
  await expect(resumenes.first()).toBeVisible();
  const colores = await page.evaluate(() => {
    const raiz = getComputedStyle(document.documentElement);
    const color = (variable: string) => {
      const prueba = document.createElement("span");
      prueba.style.color = raiz.getPropertyValue(variable);
      document.body.append(prueba);
      const valor = getComputedStyle(prueba).color;
      prueba.remove();
      return valor;
    };
    return { warning: color("--q-warning-text"), neutral: color("--q-muted-foreground") };
  });
  for (const resumen of await resumenes.all()) {
    const tono = (await resumen.getAttribute("data-tono")) as "warning" | "neutral";
    await expect(resumen).toHaveCSS("color", colores[tono]);
  }
  const fila = page.locator("main tbody tr").first();
  const enlace = fila.locator("td").first().getByRole("link");
  await expect(enlace).toHaveAttribute("href", /\/administracion\/concursos\/\d+\/\?volver=/);
  await expect(fila.getByText("Ver sorteo")).toHaveCount(0);
});

test("AC-5.8: paginación numerada con la página actual", async ({ page }) => {
  await page.goto(TODOS);
  const paginacion = page.getByRole("navigation", { name: msg("pag.nav") });
  await expect(paginacion.locator('[aria-current="page"]')).toHaveText("1");
  await expect(paginacion).toContainText(/Página\s1 de\s\d+/); // [005] T134: espacios sin corte
  // Por debajo de 768 px solo se ven la primera, la actual y la última, más "Siguiente" (RN-10).
  const siguiente = angosto(page)
    ? paginacion.getByRole("link", { name: msg("pag.siguiente") })
    : paginacion.getByRole("link", { name: msg("pag.ir_a", { n: 2 }) });
  await siguiente.click();
  await expect(page).toHaveURL(/pagina=2/);
  await expect(page.getByRole("navigation", { name: msg("pag.nav") }).locator('[aria-current="page"]')).toHaveText(
    "2",
  );
});

test("RN-03: en escritorio los filtros están desplegados, sin el botón \"Filtros (n)\"", async ({ page }) => {
  test.skip(angosto(page), "Desde 768 px");
  await page.goto(LISTADO);
  const filtros = page.locator("main details[data-filtros]");
  await expect(filtros.locator("summary")).toBeHidden();
  await expect(filtros.getByRole("button", { name: msg("listado.aplicar") })).toBeVisible();
});

test("AC-5.9: a 360 px los filtros plegados; abiertos con un error", async ({ page }) => {
  test.skip(!angosto(page), "Solo a 360 px");
  await page.goto(LISTADO);
  await expect(page.locator("main details[data-filtros]")).not.toHaveAttribute("open", "");
  await page.goto(`${LISTADO}?numero_desde=abc`);
  const filtros = page.locator("main details[data-filtros]");
  await expect(filtros).toHaveAttribute("open", "");
  const aplicar = filtros.getByRole("button", { name: msg("listado.aplicar") });
  const ancho = (await aplicar.boundingBox())!.width;
  const contenedor = (await filtros.locator("form").boundingBox())!.width;
  expect(Math.abs(ancho - contenedor)).toBeLessThanOrEqual(1);
});

test("AC-5.10, SC-003: 50 sorteos por página sin un alto desmedido", async ({ page }) => {
  await page.goto(TODOS);
  await expect(page.locator("main tbody tr")).toHaveCount(50);
  const alto = await page.evaluate(() => document.documentElement.scrollHeight);
  expect(alto).toBeLessThanOrEqual(angosto(page) ? 12_000 : 4_000);
});

test("AC-5.7: Extracción histórica solo filtra con Aplicar filtros", async ({ page }) => {
  await page.goto(EXTRACCIONES);
  const filtros = await abrirFiltros(page);
  await filtros.getByLabel(msg("ext.filtro_estado")).selectOption("finalizada");
  await expect(page).toHaveURL(new RegExp(`${EXTRACCIONES}$`));
  await filtros.getByRole("button", { name: msg("listado.aplicar") }).click();
  await expect(page).toHaveURL(/estado=finalizada/);
  await expect(aplicados(page)).toHaveCount(1);
  await aplicados(page).click();
  await expect(page).not.toHaveURL(/estado=/);
  await sinDesplazamientoHorizontal(page);
});

test("Caso límite: un filtro sin coincidencias muestra el estado vacío con los aplicados", async ({ page }) => {
  await page.goto(`${LISTADO}?numero_desde=999999`);
  await expect(aplicados(page)).toHaveCount(2); // y "Estado: No publicados" (D-24)
  await expect(page.locator("main").getByRole("link", { name: msg("listado.quitar") }).first()).toBeVisible();
});

test("Caso límite: todos los filtros aplicados pasan de línea sin desplazar la página", async ({ page }) => {
  await page.goto(
    `${LISTADO}?numero_desde=1&numero_hasta=9999&fecha_desde=2020-01-01&fecha_hasta=2026-12-31&anio=2026&estado=incompleto&revision=listo`,
  );
  expect(await aplicados(page).count()).toBeGreaterThanOrEqual(5);
  await sinDesplazamientoHorizontal(page);
});
