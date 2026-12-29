// [005] HU-04 (T072, quickstart § 4): patrón Formulario (ui/patrones.md § 3.3) contra Django y
// (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Solo abren los formularios y prueban el envío sin
// datos: no guardan nada (los guiones de [001] a [004] cubren el guardado).
import { expect, type Page, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { atiende } from "../apoyo/convivencia";
import { DATOS_005, SORTEOS_AMPLIACION } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { objetivosMinimos, principalATodoElAncho, principalesVisibles } from "../apoyo/patrones";
import { type Perfil, ingresarComo } from "../apoyo/sesion";

const SORTEO = DATOS_005.sorteos.sinResultados;
const PANEL = `/administracion/concursos/${SORTEO}/`;

async function enlaceDelPanel(page: Page, sufijo: string): Promise<string> {
  await page.goto(PANEL);
  const href = await page.locator(`main a[href$="${sufijo}"]`).first().getAttribute("href");
  if (!href) throw new Error(`Sin enlace ${sufijo} en ${PANEL}`);
  return new URL(href, page.url()).pathname;
}

type Formulario = {
  nombre: string;
  perfil: Perfil;
  ruta: (page: Page) => Promise<string>;
  /** Texto de la acción principal del pie. */
  accion: string;
  conCancelar: boolean;
};

const FORMULARIOS: Formulario[] = [
  { nombre: "Números", perfil: "admin", ruta: (p) => enlaceDelPanel(p, "/numeros/"), accion: msg("rot.adm_guardar_borrador"), conCancelar: true },
  { nombre: "Premios", perfil: "admin", ruta: (p) => enlaceDelPanel(p, "/premios/"), accion: msg("rot.adm_guardar_borrador"), conCancelar: true },
  { nombre: "Cargar a mano", perfil: "admin", ruta: async () => "/administracion/concursos/nuevo/", accion: msg("admin.crear"), conCancelar: true },
  { nombre: "Modificar sorteo", perfil: "admin", ruta: async () => `${PANEL}modificar/`, accion: msg("rot.guardar_cambios"), conCancelar: true },
  { nombre: "Registrar jugada", perfil: "usuaria", ruta: async () => "/mis-jugadas/nueva/", accion: msg("rot.registrar_jugada_boton"), conCancelar: true },
  { nombre: "Otorgar permiso", perfil: "admin", ruta: async () => "/administracion/permisos/", accion: msg("permisos.otorgar"), conCancelar: false },
];

function pieDe(page: Page, accion: string) {
  return page.locator("main .acciones-formulario", {
    has: page.getByRole("button", { name: accion, exact: true }),
  });
}

for (const f of FORMULARIOS) {
  test(`AC-4.4: ${f.nombre} con las acciones al pie`, async ({ page }) => {
    await ingresarComo(page, f.perfil);
    await page.goto(await f.ruta(page));
    const pie = pieDe(page, f.accion);
    await expect(pie).toHaveCount(1);
    const accion = pie.getByRole("button", { name: f.accion, exact: true });
    await expect(accion).toHaveAttribute("data-variante", "principal");
    const ancho = page.viewportSize()?.width ?? 1280;
    if (f.conCancelar) {
      const cancelar = pie.getByRole("link", { name: msg("rot.cancelar"), exact: true });
      await expect(cancelar).toHaveAttribute("data-variante", "secundario");
      const a = (await accion.boundingBox())!;
      const c = (await cancelar.boundingBox())!;
      if (ancho < 768) expect(a.y, "a 360 px la acción arriba y Cancelar debajo").toBeLessThan(c.y);
      else expect(c.x, "Cancelar a la izquierda de la acción").toBeLessThan(a.x);
    }
    if (ancho < 768) {
      await principalATodoElAncho(page);
      await objetivosMinimos(page);
    }
    expect(await principalesVisibles(page)).toBeLessThanOrEqual(1);
    await sinDesplazamientoHorizontal(page);
  });
}

test("AC-4.1: los seis números alineados, con rótulos de una línea", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(await enlaceDelPanel(page, "/numeros/"));
  const grupo = page.getByRole("group", { name: msg("adm.numeros_leyenda") });
  const campos = grupo.getByRole("textbox");
  await expect(campos).toHaveCount(6);
  const cajas = await campos.evaluateAll((es) =>
    es.map((e) => {
      const r = e.getBoundingClientRect();
      return { top: Math.round(r.top), ancho: Math.round(r.width) };
    }),
  );
  for (let i = 1; i <= 6; i++) {
    await expect(grupo.getByLabel(String(i), { exact: true })).toHaveAttribute("inputmode", "numeric");
  }
  const anchos = new Set(cajas.map((c) => c.ancho));
  expect(anchos.size, "columnas iguales").toBe(1);
  const filas = new Set(cajas.map((c) => c.top));
  expect(filas.size, "6 en una fila a 1280 px; 2 filas de 3 a 360 px").toBe(
    (page.viewportSize()?.width ?? 1280) < 768 ? 2 : 1,
  );
  // Rótulos de una línea.
  const altos = await grupo.locator("label").evaluateAll((es) =>
    es.map((e) => e.getClientRects().length),
  );
  expect(altos.every((n) => n === 1)).toBe(true);
});

test("AC-4.2: los disparadores de motivo son botones secundarios y piden el motivo", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  // Un sorteo "Listo para publicar" tiene bloques en Borrador ("Marcar como Observado").
  await page.goto(`/administracion/concursos/${SORTEOS_AMPLIACION.listo}/`);
  const disparador = page.locator("main summary[data-motivo]", { hasText: msg("rot.adm_marcar_observado") }).first();
  await expect(disparador).toHaveAttribute("data-variante", "secundario");
  expect((await disparador.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  test.skip(info.project.name === "sin-scripts", "La validación previa necesita scripts");
  await disparador.click();
  const formulario = page.locator("main details[open] form").first();
  await formulario.getByRole("button", { name: msg("rot.adm_observar"), exact: true }).click();
  const motivo = formulario.getByLabel(msg("rot.adm_motivo_observacion"));
  await expect(motivo).toHaveAttribute("aria-invalid", "true");
  const error = formulario.locator(".error:visible").first();
  await expect(error.locator("svg")).toHaveCount(1);
  await expect(page).toHaveURL(new RegExp(`/${SORTEOS_AMPLIACION.listo}/$`));
});

test("AC-4.3: el selector de archivos es un área rotulada con un botón de 44 px", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto("/administracion/cargas/");
  const campo = page.getByLabel(msg("carga.archivos"), { exact: true });
  const area = page.locator("main label.selector-archivos");
  await expect(area).toBeVisible();
  await expect(area).toContainText(msg("carga.archivos_ayuda"));
  const borde = await area.evaluate((e) => getComputedStyle(e).borderTopStyle);
  expect(borde).toBe("dashed");
  expect((await campo.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
});

function luminancia(rgb: string): number {
  const [r, g, b] = (rgb.match(/[\d.]+/g) ?? []).slice(0, 3).map((v) => {
    const c = Number(v) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

test("AC-4.5: el borde de una casilla no elegida contrasta ≥ 3:1 con su fondo", async ({ page }) => {
  await ingresarComo(page, "usuaria");
  await page.goto("/mis-jugadas/nueva/");
  const casilla = page.locator(".grilla-numeros label:not(:has(input:checked))").first();
  const { borde, fondo } = await casilla.evaluate((e) => {
    const estilo = getComputedStyle(e);
    let fondoDe: Element | null = e;
    let fondoColor = estilo.backgroundColor;
    while (fondoDe && /rgba\(0, 0, 0, 0\)|transparent/.test(fondoColor)) {
      fondoDe = fondoDe.parentElement;
      fondoColor = fondoDe ? getComputedStyle(fondoDe).backgroundColor : "rgb(255, 255, 255)";
    }
    return { borde: estilo.borderTopColor, fondo: fondoColor };
  });
  const [a, b] = [luminancia(borde), luminancia(fondo)].sort((x, y) => y - x);
  expect((a + 0.05) / (b + 0.05)).toBeGreaterThanOrEqual(3);
});

/** Un cambio cualquiera: Registrar jugada solo tiene casillas ([001], enmienda del 22/12/2026). */
async function cambiarAlgo(page: Page) {
  const modalidad = page.getByRole("checkbox", { name: "TRADICIONAL", exact: true });
  if (await modalidad.count()) await modalidad.check();
  else await page.locator("main form input[type=text]:visible").first().fill("1");
}

test("AC-4.6: las ayudas de importe usan el separador de miles", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(await enlaceDelPanel(page, "/premios/"));
  await expect(page.locator("main")).toContainText("1.500,50");
});

for (const caso of [
  { nombre: "Premios", perfil: "admin" as Perfil, ruta: (p: Page) => enlaceDelPanel(p, "/premios/") },
  { nombre: "Registrar jugada", perfil: "usuaria" as Perfil, ruta: async () => "/mis-jugadas/nueva/" },
]) {
  test(`AC-4.7: ${caso.nombre} avisa de los cambios sin guardar`, async ({ page }, info) => {
    test.skip(info.project.name === "sin-scripts", "Sin scripts no hay aviso");
    await ingresarComo(page, caso.perfil);
    const ruta = await caso.ruta(page);
    await page.goto(ruta);
    // Sin cambios, ninguna confirmación al salir.
    const dialogos: string[] = [];
    page.on("dialog", (d) => {
      dialogos.push(d.type());
      void d.dismiss();
    });
    await cambiarAlgo(page);
    // Cerrar o recargar con cambios: el navegador pide confirmar (beforeunload).
    await page.close({ runBeforeUnload: true });
    await expect.poll(() => dialogos).toContain("beforeunload");
  });

  test(`AC-4.7: ${caso.nombre}: Cancelar no avisa; en la interfaz nueva, un enlace interno sí`, async ({ page }, info) => {
    test.skip(info.project.name === "sin-scripts", "Sin scripts no hay aviso");
    await ingresarComo(page, caso.perfil);
    const ruta = await caso.ruta(page);
    await page.goto(ruta);
    const dialogos: { tipo: string; mensaje: string }[] = [];
    page.on("dialog", (d) => {
      dialogos.push({ tipo: d.type(), mensaje: d.message() });
      void d.dismiss(); // la persona elige quedarse
    });
    await cambiarAlgo(page);
    if (atiende(ruta) === "next") {
      // El logotipo ("QUINI_6", AC-1.9) es un enlace interno visible en todos los anchos.
      await page.locator("body > header").getByRole("link", { name: "QUINI_6", exact: true }).click();
      await expect.poll(() => dialogos.map((d) => d.mensaje)).toContain(msg("form.salir_sin_guardar"));
      await expect(page).toHaveURL(new RegExp(`${ruta}$`));
      dialogos.length = 0;
    }
    await page.locator("main [data-cancelar]").click();
    await page.waitForURL((url) => url.pathname !== ruta);
    expect(dialogos).toEqual([]);
  });
}
