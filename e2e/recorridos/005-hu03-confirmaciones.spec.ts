// [005] HU-03 (T061, quickstart § 4): las cinco confirmaciones con la misma composición (RN-09,
// ui/patrones.md § 3.5), contra Django y (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Solo abren la
// confirmación y cancelan: no eliminan ni publican nada (los guiones de [003] y [004] lo hacen).
import { expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_005, SORTEOS_AMPLIACION } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { compararConDjango, firmaPantalla } from "../apoyo/paridad";
import { principalesVisibles } from "../apoyo/patrones";
import { type Perfil, ingresarComo } from "../apoyo/sesion";

type Caso = {
  nombre: string;
  perfil: Perfil;
  /** Abre la confirmación como página aparte y devuelve su dirección. */
  abrir: (page: Page) => Promise<string>;
  /** Variante de la acción (AC-3.3). */
  variante: "destructivo" | "principal";
  conRuta: boolean;
};

async function primerHref(page: Page, desde: string, selector: string): Promise<string> {
  await page.goto(desde);
  const href = await page.locator(selector).first().getAttribute("href");
  if (!href) throw new Error(`Sin enlace ${selector} en ${desde}`);
  return new URL(href, page.url()).pathname;
}

const CASOS: Caso[] = [
  {
    nombre: "eliminar extracción",
    perfil: "admin",
    abrir: (page) =>
      primerHref(page, "/administracion/extracciones/?estado=finalizada", 'main a[href$="/eliminar/"]'),
    variante: "destructivo",
    conRuta: true,
  },
  {
    nombre: "quitar permiso",
    perfil: "admin",
    abrir: (page) => primerHref(page, "/administracion/permisos/", 'main a[href$="/quitar/"]'),
    variante: "destructivo",
    conRuta: true,
  },
  {
    nombre: "eliminar sorteo",
    perfil: "admin",
    abrir: async () => `/administracion/concursos/${DATOS_005.sorteos.unaJugada}/eliminar/`,
    variante: "destructivo",
    conRuta: true,
  },
  {
    nombre: "publicar bloque",
    perfil: "admin",
    abrir: (page) =>
      primerHref(page, `/administracion/concursos/${SORTEOS_AMPLIACION.listo}/`, 'main a[href$="/publicar/"]'),
    variante: "principal",
    conRuta: true,
  },
  {
    nombre: "eliminar jugada",
    perfil: "usuaria",
    abrir: async (page) => {
      const detalle = await primerHref(page, "/mis-jugadas/", 'main a[href^="/mis-jugadas/"]:not([href="/mis-jugadas/nueva/"])');
      return `${detalle}eliminar/`;
    },
    variante: "destructivo",
    conRuta: false,
  },
];

/** AC-3.1: posición vertical de cada parte en el orden de la composición. El foco inicial en
 * "Cancelar" puede desplazar la página (ui/patrones.md § 8): se mide desde el principio. */
async function orden(page: Page, conRuta: boolean) {
  await page.evaluate(() => window.scrollTo(0, 0));
  const tarjeta = page.locator("main [data-confirmacion]");
  const partes = [
    ...(conRuta ? [page.getByRole("navigation", { name: msg("nav.ruta") })] : []),
    page.locator("main [data-volver]"),
    tarjeta.getByRole("heading", { level: 1 }),
    tarjeta.locator("dl").first(),
    tarjeta.locator(".acciones-formulario"),
  ];
  let anterior = -1;
  for (const parte of partes) {
    const caja = await parte.boundingBox();
    expect(caja, "cada parte de la confirmación está visible").toBeTruthy();
    expect(caja!.y, "el orden de la composición (AC-3.1)").toBeGreaterThan(anterior);
    anterior = caja!.y;
  }
}

for (const caso of CASOS) {
  test(`AC-3.1 a AC-3.4: ${caso.nombre}`, async ({ page }, info: TestInfo) => {
    await ingresarComo(page, caso.perfil);
    const ruta = await caso.abrir(page);
    await page.goto(ruta);
    const tarjeta = page.locator("main [data-confirmacion]");
    await expect(tarjeta).toHaveCount(1);
    // AC-3.1: el título es una pregunta que nombra la entidad.
    await expect(tarjeta.getByRole("heading", { level: 1 })).toHaveText(/^¿.+\?$/);
    await orden(page, caso.conRuta);
    // AC-3.2: "Cancelar" secundario, con el foco al abrir.
    const cancelar = tarjeta.getByRole("link", { name: msg("rot.cancelar"), exact: true });
    await expect(cancelar).toHaveAttribute("data-variante", "secundario");
    if (info.project.name !== "sin-scripts") await expect(cancelar).toBeFocused();
    // AC-3.3: destructiva con icono o principal.
    const accion = tarjeta.locator(".acciones-formulario [type=submit]");
    await expect(accion).toHaveAttribute("data-variante", caso.variante);
    if (caso.variante === "destructivo") await expect(accion.locator("svg")).toHaveCount(1);
    // AC-3.4: a 360 px la acción arriba y "Cancelar" debajo, los dos a todo el ancho.
    if ((page.viewportSize()?.width ?? 1280) < 768) {
      const a = (await accion.boundingBox())!;
      const c = (await cancelar.boundingBox())!;
      const pie = (await tarjeta.locator(".acciones-formulario").boundingBox())!;
      expect(a.y).toBeLessThan(c.y);
      expect(Math.abs(a.width - pie.width)).toBeLessThanOrEqual(1);
      expect(Math.abs(c.width - pie.width)).toBeLessThanOrEqual(1);
    } else {
      const a = (await accion.boundingBox())!;
      const c = (await cancelar.boundingBox())!;
      expect(c.x, "Cancelar a la izquierda de la acción").toBeLessThan(a.x);
    }
    expect(await principalesVisibles(page)).toBeLessThanOrEqual(1);
    if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
    await sinDesplazamientoHorizontal(page);
    await compararConDjango(page, ruta);
  });
}

for (const caso of CASOS.slice(0, 2)) {
  test(`AC-3.5: ${caso.nombre} desde el menú ⋮ abre un diálogo con la misma confirmación`, async ({ page }, info) => {
    test.skip(info.project.name === "sin-scripts", "Con scripts: el diálogo");
    await ingresarComo(page, caso.perfil);
    const ruta = await caso.abrir(page);
    await page.goto(ruta);
    const pagina = await firmaPantalla(page);
    const listado = caso.nombre === "quitar permiso" ? "/administracion/permisos/" : "/administracion/extracciones/?estado=finalizada";
    await page.goto(listado);
    const menu = page.locator(`details.menu-acciones:has(a[href="${ruta}"])`).first();
    const boton = menu.locator("summary");
    await boton.click();
    await menu.locator(`a[href="${ruta}"]`).click();
    const dialogo = page.getByRole("alertdialog");
    await expect(dialogo).toBeVisible();
    await expect(dialogo.locator("[data-cancelar]")).toBeFocused();
    // Misma firma que la página aparte, sin la ruta ni "Volver" (que solo tiene la página).
    const titulo = await dialogo.getByRole("heading", { level: 1 }).textContent();
    expect(titulo?.trim()).toBe(pagina.h1);
    await expect(dialogo).toHaveAccessibleName(pagina.h1 ?? "");
    const botones = await dialogo.locator("[data-variante]").evaluateAll((es) =>
      es.map((e) => e.getAttribute("aria-label") ?? (e.textContent ?? "").replace(/\s+/g, " ").trim()),
    );
    expect(botones).toEqual(pagina.botones);
    await sinIncidenciasGraves(page);
    // Escape cierra sin efecto y el foco vuelve al ⋮.
    await page.keyboard.press("Escape");
    await expect(dialogo).toBeHidden();
    await expect(boton).toBeFocused();
    // "Cancelar" también cierra sin efecto.
    await boton.click();
    await menu.locator(`a[href="${ruta}"]`).click();
    await expect(dialogo).toBeVisible();
    await dialogo.locator("[data-cancelar]").click();
    await expect(dialogo).toBeHidden();
    await expect(page).toHaveURL(new RegExp(listado.replace(/[?]/g, "\\?") + "$"));
  });
}
