// [005] HU-01 (T012, quickstart § 4): correcciones de los defectos que afectan los datos y la
// lectura, contra Django y (detrás de Caddy, E2E_RUTAS_NEXT) Next.js. Un test por escenario.
import { expect, type Page, test, type TestInfo } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { DATOS_005 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { compararConDjango } from "../apoyo/paridad";
import { objetivosMinimos, palabrasSinPartir } from "../apoyo/patrones";
import { ingresarComo } from "../apoyo/sesion";

const { sorteos } = DATOS_005;
const BASE = "/administracion/concursos";

async function revisar(page: Page, info: TestInfo) {
  if (info.project.name !== "sin-scripts") await sinIncidenciasGraves(page);
  await sinDesplazamientoHorizontal(page);
  await compararConDjango(page, new URL(page.url()).pathname + new URL(page.url()).search);
}

test("AC-1.1: cada campo de premios queda bajo su encabezado y, a 360 px, con su rótulo", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto(`${BASE}/${sorteos.sinResultados}/primer-sorteo/premios/`);
  const tabla = page.locator("main table").first();
  const encabezados = tabla.locator("thead th");
  const fila = tabla.locator("tbody tr").first();
  const campos = fila.locator("input");
  await expect(campos).toHaveCount(4);
  if ((page.viewportSize()?.width ?? 1280) >= 768) {
    for (let i = 0; i < 4; i++) {
      const th = await encabezados.nth(i + 1).boundingBox();
      const campo = await campos.nth(i).boundingBox();
      expect(th && campo, `columna ${i + 1}`).toBeTruthy();
      const centro = campo!.x + campo!.width / 2;
      expect(centro, `campo ${i + 1} dentro de su encabezado`).toBeGreaterThanOrEqual(th!.x);
      expect(centro, `campo ${i + 1} dentro de su encabezado`).toBeLessThanOrEqual(th!.x + th!.width);
    }
  } else {
    for (let i = 0; i < 4; i++) {
      const id = await campos.nth(i).getAttribute("id");
      await expect(page.locator(`label[for="${id}"]`)).toBeVisible();
    }
  }
  await revisar(page, info);
});

test("AC-1.2: ninguna palabra partida entre 768 y 1280 px con sesión de administrador", async ({ page }, info) => {
  test.skip(info.project.name !== "escritorio", "Recorre los anchos dentro de un solo proyecto");
  await ingresarComo(page, "admin", `${BASE}/`);
  for (const ancho of [768, 820, 880, 1024, 1280]) {
    await page.setViewportSize({ width: ancho, height: 800 });
    await page.goto(`${BASE}/`);
    await palabrasSinPartir(page, "body > header nav a, main th");
    // "Menú" se ve en todos los anchos (ui/patrones.md § 4.2, 09/12/2026); las secciones, solo
    // desde 1024 px sin abrirlo.
    const menu = page.getByRole("button", { name: msg("nav.menu") });
    await expect(menu, `"Menú" visible a ${ancho} px`).toBeVisible();
    const seccion = page.getByRole("navigation", { name: msg("nav.principal") }).getByRole("link", { name: msg("nav.resultados") });
    if (ancho < 1024) await expect(seccion, `secciones plegadas a ${ancho} px`).toBeHidden();
    else await expect(seccion, `secciones a la vista a ${ancho} px`).toBeVisible();
    await sinDesplazamientoHorizontal(page);
  }
  // Un correo escrito por una persona pasa de línea sin desplazamiento horizontal.
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto("/administracion/permisos/");
  await sinDesplazamientoHorizontal(page);
});

test("AC-1.3: ruta de Eliminar sorteo con el número", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto(`${BASE}/${sorteos.unaJugada}/eliminar/`);
  const ruta = page.getByRole("navigation", { name: msg("nav.ruta") });
  await expect(ruta.locator('[aria-current="page"]')).toHaveText(msg("eliminar.ruta", { numero: sorteos.unaJugada }));
  await expect(ruta).toContainText(`${msg("adm.titulo")}`);
  await revisar(page, info);
});

test("AC-1.4: singular con una cantidad igual a 1", async ({ page }) => {
  await ingresarComo(page, "admin");
  await page.goto(`${BASE}/${sorteos.unaJugada}/eliminar/`);
  await expect(page.getByText(msg("eliminar.jugadas_uno"))).toBeVisible();

  const { modalidad, desde, hasta } = DATOS_005.periodoUnHueco;
  await page.goto(`/estadisticas/?modalidad=${modalidad}&desde=${desde}&hasta=${hasta}`);
  await expect(page.getByText(msg("est.huecos_uno"))).toBeVisible();

  await page.context().clearCookies();
  await ingresarComo(page, "usuaria", "/mis-jugadas/");
  const fila = page.locator("main tr, main li").filter({ hasText: String(sorteos.unaJugada) }).first();
  await fila.locator('a[href^="/mis-jugadas/"]').first().click();
  await expect(page.getByText(msg("comp.aciertos_sin_premio_uno"), { exact: false }).first()).toBeVisible();
  await expect(page.locator("main")).not.toContainText("1 aciertos");
});

test("AC-1.5: un sorteo inexistente responde 404 con la página común", async ({ page }) => {
  const respuesta = await page.goto("/resultados/1/");
  expect(respuesta?.status()).toBe(404);
  await expect(page.getByRole("heading", { level: 1, name: msg("gral.titulo_pagina_inexistente") })).toBeVisible();
  await expect(page.getByRole("link", { name: msg("gral.volver_resultados") })).toBeVisible();
  expect((await page.evaluate(() => document.body.innerText)).trim().length).toBeGreaterThan(0);
});

test("AC-1.6: el bloque con una corrección en preparación lo indica en su encabezado", async ({ page }, info) => {
  await ingresarComo(page, "admin");
  await page.goto(`${BASE}/${sorteos.correccion}/`);
  const encabezado = page.locator("main h3").filter({ hasText: /^Números/ }).first();
  await expect(encabezado).toContainText(msg("rot.adm_correccion_insignia"));
  await revisar(page, info);
});

test("AC-1.7: sin scripts, un solo control de calendario y la misma grilla de números", async ({ page }, info) => {
  test.skip(info.project.name !== "sin-scripts", "Comportamiento sin scripts");
  await page.goto("/estadisticas/");
  await expect(page.getByRole("button", { name: /calendario/i })).toHaveCount(0);
  await ingresarComo(page, "usuaria", "/mis-jugadas/nueva/");
  await expect(page.locator(".grilla-numeros input")).toHaveCount(46);
  await expect(page.getByRole("button", { name: /calendario/i })).toHaveCount(0);
  await compararConDjango(page, "/mis-jugadas/nueva/");
});

test("AC-1.8: atajos de período y alternativas de cuenta de al menos 44 px a 360 px", async ({ page }, info) => {
  test.skip(info.project.name !== "movil", "Objetivos táctiles a 360 px");
  for (const ruta of ["/estadisticas/", "/ingresar/", "/registrarse/"]) {
    await page.goto(ruta);
    await objetivosMinimos(page);
  }
});

test("AC-1.9: el logotipo se activa por su texto visible", async ({ page }) => {
  await page.goto("/resultados/");
  const enlace = page.getByRole("link", { name: "QUINI_6", exact: true });
  await expect(enlace).toBeVisible();
  await expect(enlace).toHaveAttribute("translate", "no");
});

test("AC-1.10: cada encabezado de columna con la alineación de sus cifras", async ({ page }, info) => {
  test.skip(info.project.name !== "escritorio", "Tablas en escritorio");
  async function alineacionesIguales() {
    const columnas = await page.locator("main table").first().evaluate((tabla) => {
      const ths = Array.from(tabla.querySelectorAll("thead th"));
      const fila = tabla.querySelector("tbody tr");
      const celdas = fila ? Array.from(fila.children) : [];
      // Un encabezado sin texto visible (el del menú ⋮, solo para lectores) no tiene qué alinear.
      const visible = (th: Element) =>
        Array.from(th.childNodes).some((n) =>
          n.nodeType === Node.TEXT_NODE ? Boolean(n.textContent?.trim()) : !(n as Element).matches(".visualmente-oculto"),
        );
      return ths.filter(visible).map((th) => ({
        i: ths.indexOf(th),
        titulo: (th.textContent ?? "").trim(),
        th: getComputedStyle(th).textAlign,
        td: celdas[ths.indexOf(th)] ? getComputedStyle(celdas[ths.indexOf(th)]!).textAlign : null,
      }));
    });
    for (const c of columnas) {
      if (c.td === null) continue;
      const izquierda = (a: string) => (["start", "left"].includes(a) ? "left" : a);
      expect(izquierda(c.th), `encabezado "${c.titulo}" alineado como sus celdas`).toBe(izquierda(c.td));
      if (/sorteo|fecha/i.test(c.titulo)) expect(izquierda(c.th), `"${c.titulo}" a la izquierda`).toBe("left");
    }
  }
  await page.goto("/resultados/");
  await alineacionesIguales();
  await ingresarComo(page, "usuaria", "/mis-jugadas/");
  await alineacionesIguales();
  await page.context().clearCookies();
  // Una extracción terminada (la primera del listado puede estar en curso, sin tablas).
  await ingresarComo(page, "admin", "/administracion/extracciones/?estado=finalizada");
  await page.locator('main a[href^="/administracion/extracciones/"][href$="/"]').first().click();
  await alineacionesIguales();
});

test("AC-1.11: en Registrar jugada, Número y Agregar separados de la grilla con el espacio del formulario", async ({ page }, info) => {
  test.skip(info.project.name !== "movil", "A 360 px");
  await ingresarComo(page, "usuaria", "/mis-jugadas/nueva/");
  const medidas = await page.evaluate(() => {
    const grilla = document.querySelector(".grilla-numeros")!.getBoundingClientRect();
    const campo = document.querySelector('label[for="id_numero_escrito"]')!.closest(".campo")!.getBoundingClientRect();
    const formulario = document.querySelector("#form-jugada")!;
    return { distancia: campo.top - grilla.bottom, gap: parseFloat(getComputedStyle(formulario).rowGap) };
  });
  expect(Math.round(medidas.distancia)).toBe(Math.round(medidas.gap));
});
