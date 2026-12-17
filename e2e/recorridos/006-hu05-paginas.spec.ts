// [006] HU-05 (T046, quickstart § 3.E): recorrer los premios por páginas y compartir la simulación
// (AC-5.1 a AC-5.6, SC-005, R-08). Composición de ui/patrones.md § 5.6: "Premios" (h2 #premios,
// tabindex="-1") → BarraResultados ("Premios 1 a 20 de 24", sin filtros) → DataTable → Pagination
// común de [005] RN-10, con enlaces que conservan n1…n6, desde y hasta y llevan a #premios.
//
// Usa la serie de febrero de 2025 de preparar_e2e (DATOS_006.serie): con COMBINACION_CON_PREMIOS,
// 24 premios, es decir dos páginas (20 + 4). Contra Django y, detrás de Caddy (E2E_BASE_URL,
// E2E_CONVIVENCIA=1, E2E_RUTAS_NEXT=/simulacion*), contra Next.js: cada navegación comprueba con
// X-Interfaz quién la atendió. El proyecto "sin-scripts" corre los mismos casos (AC-5.5: "con y
// sin scripts"). Solo consulta.
import { expect, type Page, type Response, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { atiende, CONVIVENCIA, interfaz } from "../apoyo/convivencia";
import { COMBINACION_CON_PREMIOS, DATOS_006 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";
import { ingresarComo } from "../apoyo/sesion";

const RUTA = "/simulacion/";
const { desde: DESDE, hasta: HASTA, premios: TOTAL } = DATOS_006.serie;
const POR_PAGINA = 20;
const PAGINAS = Math.ceil(TOTAL / POR_PAGINA); // 2
const EN_LA_ULTIMA = TOTAL - POR_PAGINA * (PAGINAS - 1); // 4
/** AC-5.6: los mismos números, desordenados y con "7" sin cero. */
const DESORDENADA = ["42", "7", "15", "03", "28", "11"];

const dosDigitos = (n: number | string) => String(n).padStart(2, "0");
/** El catálogo usa espacio sin corte en "Página ‹n› de ‹m›" y "N.º ‹n›" (CLAUDE.md, Interfaz). */
const normalizar = (texto: string) => texto.replace(/\s+/g, " ").trim();

const numero = (page: Page, n: number) => page.getByLabel(msg("sim.numero_n", { n }), { exact: true });
const fecha = (page: Page, campo: "desde" | "hasta") =>
  page.getByLabel(msg(campo === "desde" ? "listado.fecha_desde" : "listado.fecha_hasta"), { exact: true });
const premios = (page: Page) => page.locator("main section").filter({ has: page.locator("h2#premios") });
const barra = (page: Page) => premios(page).locator("[data-barra-resultados]").getByRole("status");
const filas = (page: Page) => premios(page).getByRole("table").locator("tbody tr");
const paginacion = (page: Page) => page.getByRole("navigation", { name: msg("pag.nav") });

/** Quién atendió la navegación: con el enrutador, la aplicación que corresponde a la ruta. */
function atendidaPor(respuesta: Response | null, ruta: string) {
  const esperada = atiende(ruta);
  if (!CONVIVENCIA || esperada === null) return;
  expect(interfaz(respuesta), `${ruta} debía atenderla ${esperada}`).toBe(esperada);
}

async function abrir(page: Page, ruta: string) {
  atendidaPor(await page.goto(ruta), ruta);
}

/** Dirección de la simulación de la serie, como la arma el formulario. */
function direccion(numeros: readonly (number | string)[] = COMBINACION_CON_PREMIOS, pagina?: string) {
  const parametros = new URLSearchParams(numeros.map((n, i) => [`n${i + 1}`, dosDigitos(n)]));
  parametros.set("desde", DESDE);
  parametros.set("hasta", HASTA);
  if (pagina !== undefined) parametros.set("pagina", pagina);
  return `${RUTA}?${parametros}`;
}

/** "Premios 21 a 24 de 24" y "Página 2 de 2", con la página actual señalada. */
async function enLaPagina(page: Page, n: number) {
  const desde = (n - 1) * POR_PAGINA + 1;
  const hasta = Math.min(n * POR_PAGINA, TOTAL);
  await expect(barra(page)).toHaveText(msg("sim.barra_premios", { desde, hasta, total: TOTAL }));
  await expect(filas(page)).toHaveCount(hasta - desde + 1);
  const nav = paginacion(page);
  await expect(nav).toBeVisible();
  expect(normalizar(await nav.innerText())).toContain(normalizar(msg("pag.pagina", { n, m: PAGINAS })));
  const actual = nav.locator('[aria-current="page"]');
  await expect(actual).toHaveText(String(n));
  // El número actual se lee: contraste AA entre su texto y su relleno. axe no lo marcó (T049 encontró
  // blanco sobre blanco en Django y blanco sobre celeste claro en oscuro, en las dos interfaces).
  const { fondo, texto } = await actual.evaluate((a) => {
    const s = getComputedStyle(a);
    return { fondo: s.backgroundColor, texto: s.color };
  });
  expect(contraste(texto, fondo), `contraste del número actual (${texto} sobre ${fondo})`).toBeGreaterThanOrEqual(4.5);
}

/** Relación de contraste WCAG entre dos colores `rgb(…)` opacos. */
function contraste(a: string, b: string): number {
  const luminancia = (color: string) => {
    const [r, g, bl] = (color.match(/\d+(\.\d+)?/g) ?? ["0", "0", "0"]).slice(0, 3).map((c) => {
      const v = Number(c) / 255;
      return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl;
  };
  const [claro, oscuro] = [luminancia(a), luminancia(b)].sort((x, y) => y - x);
  return (claro + 0.05) / (oscuro + 0.05);
}

/** Sigue un enlace de la paginación y espera la página nueva (comprueba quién la atendió). */
async function seguir(page: Page, nombre: string) {
  const navegacion = page.waitForResponse(
    (r) => r.request().isNavigationRequest() && new URL(r.url()).pathname === RUTA,
  );
  await paginacion(page).getByRole("link", { name: nombre, exact: true }).click();
  const respuesta = await navegacion;
  await page.waitForURL((url) => url.searchParams.has("pagina"));
  const url = new URL(page.url());
  atendidaPor(respuesta, `${url.pathname}${url.search}`);
  return url;
}

/** AC-5.5: la vista queda en "Premios": el título se ve y el foco (o el punto de partida del foco,
 * con tabindex="-1") está en él, así que Tab lleva al primer dato del listado. */
async function enElTituloDePremios(page: Page) {
  const titulo = page.getByRole("heading", { level: 2, name: msg("sim.titulo_premios"), exact: true });
  await expect(titulo).toBeInViewport();
  await page.keyboard.press("Tab");
  const enfocado = await page.evaluate(() => {
    const activo = document.activeElement;
    const primero = document.querySelector("#premios ~ * table tbody a, #premios ~ table tbody a");
    return { esElPrimero: activo !== null && activo === primero, texto: activo?.textContent ?? "" };
  });
  expect(enfocado.esElPrimero, `Tab desde "Premios" lleva al primer renglón (fue a "${enfocado.texto}")`).toBe(true);
}

/** Texto del resultado (resumen, barra y listado), para comparar dos aperturas de una dirección. */
async function textoDelResultado(page: Page) {
  await expect(barra(page)).toBeVisible();
  const resumen = await page.locator("main [data-lista-datos]").innerText();
  return normalizar(`${resumen}\n${await premios(page).innerText()}`);
}

async function revisar(page: Page, proyecto: string) {
  expect(await principalesVisibles(page), "'Simular' es el único principal").toBe(1);
  if (proyecto !== "sin-scripts") await sinIncidenciasGraves(page); // axe necesita scripts
  await sinDesplazamientoHorizontal(page);
}

test("20 premios por página con el total y la paginación común; la página 2 conserva la consulta y queda en 'Premios' (AC-5.1, AC-5.5)", async ({
  page,
}, info) => {
  await abrir(page, direccion());
  await enLaPagina(page, 1);
  // ui/patrones.md § 5.6: título → barra → tabla → paginación, sin filtros aplicados.
  await expect(premios(page).getByRole("list", { name: msg("filtro.lista") })).toHaveCount(0);
  const [cajaBarra, cajaTabla, cajaPaginas] = await Promise.all([
    barra(page).boundingBox(),
    premios(page).getByRole("table").boundingBox(),
    paginacion(page).boundingBox(),
  ]);
  expect(cajaBarra!.y).toBeLessThan(cajaTabla!.y);
  expect(cajaPaginas!.y).toBeGreaterThanOrEqual(cajaTabla!.y + cajaTabla!.height - 1);
  await revisar(page, info.project.name);

  const url = await seguir(page, msg("pag.siguiente"));
  // AC-5.1, R-08: los números, el período y la página en la dirección, y el ancla #premios.
  expect(url.hash).toBe("#premios");
  expect(Object.fromEntries(url.searchParams)).toEqual({
    ...Object.fromEntries(COMBINACION_CON_PREMIOS.map((n, i) => [`n${i + 1}`, dosDigitos(n)])),
    desde: DESDE,
    hasta: HASTA,
    pagina: "2",
  });
  await enLaPagina(page, 2);
  await enElTituloDePremios(page);
  // El formulario conserva lo consultado.
  for (const [i, n] of COMBINACION_CON_PREMIOS.entries()) await expect(numero(page, i + 1)).toHaveValue(dosDigitos(n));
  await expect(fecha(page, "desde")).toHaveValue(DESDE);
  await expect(fecha(page, "hasta")).toHaveValue(HASTA);
  await revisar(page, info.project.name);

  // Y vuelve a la página 1 con su número, también a "Premios".
  await seguir(page, msg("pag.ir_a", { n: 1 }));
  await enLaPagina(page, 1);
  await enElTituloDePremios(page);
});

test("recargar y volver con 'Atrás' muestran la misma página (AC-5.3)", async ({ page }) => {
  await abrir(page, direccion());
  await seguir(page, msg("pag.siguiente"));
  await enLaPagina(page, 2);
  await page.reload();
  await enLaPagina(page, 2);
  await page.goBack();
  await expect(page).not.toHaveURL(/pagina=/);
  await enLaPagina(page, 1);
  await page.goForward();
  await expect(page).toHaveURL(/pagina=2/);
  await enLaPagina(page, 2);
});

test("la misma dirección en otra ventana sin sesión y con sesión muestra el mismo resultado (AC-5.2, SC-005)", async ({
  page,
  browser,
}, info) => {
  const ruta = `${direccion(COMBINACION_CON_PREMIOS, "2")}#premios`;
  await abrir(page, ruta);
  await enLaPagina(page, 2);
  const original = await textoDelResultado(page);

  // Otra ventana, sin la sesión ni el historial de la primera (las opciones del proyecto).
  const { viewport, colorScheme, javaScriptEnabled } = info.project.use;
  const otra = await browser.newContext({
    viewport,
    colorScheme,
    javaScriptEnabled,
    locale: "es-AR",
    timezoneId: "America/Argentina/Buenos_Aires",
  });
  const nueva = await otra.newPage();
  await abrir(nueva, `${new URL(page.url()).origin}${ruta}`);
  expect(await textoDelResultado(nueva), "sin sesión, en otra ventana").toBe(original);
  await otra.close();

  // Con sesión, la misma dirección (después de ingresar vuelve a ella).
  await ingresarComo(page, DATOS_006.jugada2015.perfil, ruta);
  await expect(page).toHaveURL(/pagina=2/);
  expect(await textoDelResultado(page), "con sesión").toBe(original);
});

for (const caso of [
  { pagina: "99", muestra: PAGINAS, nombre: "una página mayor que la última muestra la última" },
  { pagina: "0", muestra: 1, nombre: "la página 0 muestra la primera" },
  { pagina: "abc", muestra: 1, nombre: "una página que no es un número muestra la primera" },
]) {
  test(`${caso.nombre}, sin redirigir (AC-5.4)`, async ({ page }, info) => {
    await abrir(page, direccion(COMBINACION_CON_PREMIOS, caso.pagina));
    await expect(page).toHaveURL(new RegExp(`[?&]pagina=${caso.pagina}(&|$)`)); // sin redirigir
    await enLaPagina(page, caso.muestra);
    await revisar(page, info.project.name);
  });
}

test("los números en otro orden dan el mismo resultado, ordenado en el resumen y como se ingresaron en los campos (AC-5.6)", async ({
  page,
}) => {
  await abrir(page, direccion());
  const ordenada = await textoDelResultado(page);

  await abrir(page, RUTA);
  for (const [i, n] of DESORDENADA.entries()) await numero(page, i + 1).fill(n);
  await fecha(page, "desde").fill(DESDE);
  await fecha(page, "hasta").fill(HASTA);
  await page.getByRole("button", { name: msg("sim.simular") }).click();
  await page.waitForURL((url) => url.searchParams.has("n1"));
  expect(await textoDelResultado(page)).toBe(ordenada);
  // Los campos, en el orden ingresado y en dos dígitos; los enlaces de página, también.
  for (const [i, n] of DESORDENADA.entries()) await expect(numero(page, i + 1)).toHaveValue(dosDigitos(n));
  const url = await seguir(page, msg("pag.siguiente"));
  expect(DESORDENADA.map((_, i) => url.searchParams.get(`n${i + 1}`))).toEqual(DESORDENADA.map((n) => dosDigitos(n)));
  await enLaPagina(page, 2);
});

test("con una consulta en la dirección la página no se indexa; sin ella, sí (R-08)", async ({ page }) => {
  const robots = page.locator('head meta[name="robots"]');
  for (const ruta of [direccion(), direccion(COMBINACION_CON_PREMIOS, "2"), `${RUTA}?n1=03&n2=99`]) {
    await abrir(page, ruta);
    await expect(robots, ruta).toHaveAttribute("content", "noindex");
  }
  for (const ruta of [RUTA, `${RUTA}?desde=${DESDE}&pagina=2`]) {
    await abrir(page, ruta);
    await expect(robots, ruta).toHaveCount(0);
  }
});
