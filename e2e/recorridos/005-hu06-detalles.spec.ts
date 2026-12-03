// [005] HU-06 (T101, quickstart § 4): patrón Detalle (ui/patrones.md § 3.2 y § 5.3) contra Django y
// (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Solo consulta: no publica ni modifica nada.
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_005, SORTEOS_AMPLIACION } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { abrirJugadaComparada, principalesVisibles } from "../apoyo/patrones";
import { type Perfil, ingresarComo } from "../apoyo/sesion";

const PANEL = (n: number) => `/administracion/concursos/${n}/`;
const angosto = (page: Page) => (page.viewportSize()?.width ?? 1280) < 768;

async function primerHref(page: Page, desde: string, selector: string): Promise<string> {
  await page.goto(desde);
  const href = await page.locator(selector).first().getAttribute("href");
  if (!href) throw new Error(`Sin enlace ${selector} en ${desde}`);
  return new URL(href, page.url()).pathname;
}

/** AC-6.1: título, insignia junto a él y datos de la entidad en una lista de datos. */
async function encabezadoDeDetalle(page: Page, conInsignia = true) {
  const encabezado = page.locator("main [data-encabezado-pagina]");
  await expect(encabezado.getByRole("heading", { level: 1 })).toHaveCount(1);
  if (conInsignia) await expect(encabezado.locator("[data-insignia], [data-insignia-estado]").first()).toBeVisible();
  // AC-6.6: ninguna insignia con el alias viejo.
  await expect(page.locator("main .estado")).toHaveCount(0);
}

const DETALLES: { nombre: string; perfil: Perfil; ruta: (page: Page) => Promise<string>; insignia: boolean }[] = [
  { nombre: "panel del sorteo", perfil: "admin", ruta: async () => PANEL(SORTEOS_AMPLIACION.listo), insignia: true },
  { nombre: "detalle público", perfil: "usuaria", ruta: async () => `/resultados/${DATOS_005.sorteos.unaJugada}/`, insignia: true },
  {
    nombre: "detalle de extracción",
    perfil: "admin",
    ruta: (p) => primerHref(p, "/administracion/extracciones/?estado=finalizada", "main tbody td:first-child a"),
    insignia: true,
  },
  {
    nombre: "detalle de jugada",
    perfil: "usuaria",
    ruta: (p) => primerHref(p, "/mis-jugadas/", 'main tbody td:first-child a[href^="/mis-jugadas/"]'),
    insignia: false,
  },
];

for (const d of DETALLES) {
  test(`AC-6.1, AC-6.6: ${d.nombre}`, async ({ page }, info) => {
    await ingresarComo(page, d.perfil);
    await page.goto(await d.ruta(page));
    await encabezadoDeDetalle(page, d.insignia);
    const acciones = page.locator("main [data-encabezado-pagina] [data-variante]");
    if ((await acciones.count()) > 0 && angosto(page)) {
      const h1 = (await page.locator("main h1").boundingBox())!;
      expect((await acciones.first().boundingBox())!.y, "acciones debajo del título a 360 px").toBeGreaterThan(h1.y);
    }
    if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
    await sinDesplazamientoHorizontal(page);
  });
}

test("AC-6.2: solo el bloque listo tiene su paso siguiente como principal", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(PANEL(SORTEOS_AMPLIACION.listo));
  expect(await principalesVisibles(page, { porSeccion: "[data-bloque]" })).toBeGreaterThan(0);
  const bloques = page.locator("main [data-bloque]");
  for (const bloque of await bloques.all()) {
    const publicar = bloque.locator('a[href$="/publicar/"]');
    if ((await publicar.count()) === 0) continue;
    const listo = (await bloque.getAttribute("data-listo")) === "true";
    await expect(publicar).toHaveAttribute("data-variante", listo ? "principal" : "secundario");
    const editar = bloque.getByRole("link", { name: "Editar", exact: true });
    if (await editar.count()) await expect(editar).toHaveAttribute("data-variante", "secundario");
  }
  // Un sorteo con todo publicado no tiene ningún principal.
  await page.goto(PANEL(SORTEOS_AMPLIACION.primero));
  await expect(page.locator('main [data-bloque] [data-variante="principal"]')).toHaveCount(0);
});

test("AC-6.3: cada modalidad es una sección con su título, sin tarjetas dentro de tarjetas", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(PANEL(SORTEOS_AMPLIACION.listo));
  const secciones = page.locator("main section[aria-labelledby]");
  expect(await secciones.count()).toBeGreaterThan(0);
  for (const s of await secciones.all()) {
    await expect(s.getByRole("heading", { level: 2 })).toHaveCount(1);
  }
  await expect(page.locator("main .rounded-card .rounded-card")).toHaveCount(0);
});

test("AC-6.4, AC-6.8: detalle de extracción con su título y el aviso de la misma severidad", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(await primerHref(page, "/administracion/extracciones/?estado=con-error", "main tbody td:first-child a"));
  await expect(page.locator("main h1")).toHaveText(/^Extracción del \d{2}\/\d{2}\/\d{4}/);
  await expect(page.locator("main dl").first()).toBeVisible();
  // La insignia es "danger" y el aviso también.
  await expect(page.locator("main [data-insignia-estado='con-error']").first()).toBeVisible();
  // Aviso con la variante "danger" (borde de error), no informativo.
  await expect(page.locator("main .border-danger.bg-danger-soft").first()).toBeVisible();
});

test("AC-6.5: premios del sorteo de una extracción en una tabla, categorías en filas", async ({ page }) => {
  await ingresarComo(page, "admin");
  const detalle = await primerHref(page, "/administracion/extracciones/?estado=finalizada", "main tbody td:first-child a");
  await page.goto(await primerHref(page, detalle, 'main tbody td:first-child a[href*="/sorteos/"]'));
  const tablas = page.locator("main section[aria-labelledby] table[data-premios]");
  expect(await tablas.count()).toBeGreaterThan(0);
  const tabla = tablas.first();
  // Una fila por categoría, encabezada por su nombre; los datos en columnas.
  expect(await tabla.locator("tbody tr").count()).toBeGreaterThan(1);
  expect(await tabla.locator("thead th").count()).toBeGreaterThan(2);
  if (angosto(page)) {
    // A 360 px, cada categoría es una tarjeta: la fila se apila con sus rótulos visibles.
    const fila = (await tabla.locator("tbody tr").first().boundingBox())!;
    expect(fila.width).toBeLessThanOrEqual(page.viewportSize()!.width);
  }
  await sinDesplazamientoHorizontal(page);
});

test("AC-6.7: la cantidad de aciertos aparece una sola vez por modalidad", async ({ page }) => {
  await ingresarComo(page, "usuaria");
  await abrirJugadaComparada(page);
  for (const bloque of await page.locator("main .comparacion__bloque").all()) {
    const texto = (await bloque.innerText()).replace(/\s+/g, " ");
    expect(texto.match(/\b\d+ aciertos?\b/g)?.length ?? 0, "aciertos una sola vez").toBeLessThanOrEqual(1);
  }
});

test("AC-6.9: historial vacío y sorteo sin modalidades con el estado vacío común", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(`${PANEL(DATOS_005.sorteos.sinResultados)}historial/`);
  await expect(page.locator("main [data-estado-vacio]")).toBeVisible();
  await page.goto(PANEL(DATOS_005.sorteos.sinModalidades));
  await expect(page.locator("main [data-estado-vacio]")).toBeVisible();
});
