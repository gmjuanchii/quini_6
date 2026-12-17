// [006] HU-04 (T042, quickstart § 3.D): acotar la simulación a un período con "Fecha desde" y
// "Fecha hasta" (AC-4.1 a AC-4.5, RN-07, FR-002, FR-007, FR-010). Las fechas se eligen en el
// fieldset "Período (opcional)" de ui/patrones.md § 5.6 (siempre desplegado, en la misma fila desde
// 768 px), con el <input type="date"> del navegador (e2e/apoyo/calendario.ts) y sin showPicker()
// (D-27). El período elegido se ve en el resumen, ambos extremos se incluyen y, sin sorteos en el
// período, el mensaje de ausencia de información con 0 sorteos considerados.
//
// Los sorteos son los de preparar_e2e: la serie de febrero de 2025 (DATOS_006.serie y
// DATOS_006.periodos.serie) y un período sin sorteos publicados (DATOS_006.periodos.sinSorteos, el
// ejemplo de AC-4.1). Los extremos del histórico dependen de todo el escenario (y de los guiones que
// publican sorteos en la misma base), así que AC-4.2 los lee de la simulación sin período.
//
// Contra Django y, detrás de Caddy (E2E_BASE_URL, E2E_CONVIVENCIA=1, E2E_RUTAS_NEXT=/simulacion*),
// contra Next.js: cada navegación comprueba con X-Interfaz quién la atendió. Solo consulta.
import { expect, type Page, type Response, test } from "@playwright/test";

import { sinIncidenciasGraves } from "../apoyo/accesibilidad";
import { completarFechaNativa, llamadasAShowPicker, vigilarShowPicker } from "../apoyo/calendario";
import { atiende, CONVIVENCIA, interfaz } from "../apoyo/convivencia";
import { COMBINACION_CON_PREMIOS, DATOS_006 } from "../apoyo/datos";
import { sinDesplazamientoHorizontal } from "../apoyo/desborde";
import { msg } from "../apoyo/mensajes";
import { principalesVisibles } from "../apoyo/patrones";

const RUTA = "/simulacion/";
const COLUMNA = { sorteo: 0, fecha: 1 } as const;
const { serie: SERIE, sinSorteos: SIN_SORTEOS } = DATOS_006.periodos;

type Periodo = { desde?: string; hasta?: string };
type Renglon = { sorteo: number; fecha: string };

const dosDigitos = (n: number) => String(n).padStart(2, "0");
/** "2025-02-01" → "01/02/2025" (fecha_ar / lib/formato.ts). */
const fechaAr = (iso: string) => iso.split("-").reverse().join("/");
/** "01/02/2025" → "2025-02-01", para comparar fechas como texto. */
const iso = (ar: string) => ar.split("/").reverse().join("-");
const escapar = (texto: string) => texto.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
/** El catálogo usa espacio sin corte en "N.º ‹n›" ([003] CLAUDE.md, Interfaz). */
const normalizar = (texto: string) => texto.replace(/\s+/g, " ").trim();

const numero = (page: Page, n: number) => page.getByLabel(msg("sim.numero_n", { n }), { exact: true });
const fecha = (page: Page, campo: "desde" | "hasta") =>
  page.getByLabel(msg(campo === "desde" ? "listado.fecha_desde" : "listado.fecha_hasta"), { exact: true });
const resumen = (page: Page) => page.getByRole("heading", { level: 2, name: msg("sim.resumen") });
const tabla = (page: Page) => page.locator("main").getByRole("table");
const vacio = (page: Page) => page.locator('main [data-estado-vacio="sin_resultados"]');

/** Valor (`dd`) de un dato del resumen (`ListaDatos`), por su rótulo exacto. */
function dato(page: Page, rotulo: string) {
  return page
    .locator("main [data-lista-datos] dt")
    .filter({ hasText: new RegExp(`^\\s*${escapar(rotulo)}\\s*$`) })
    .locator("xpath=following-sibling::dd[1]");
}

/** Quién atendió la navegación: con el enrutador, la aplicación que corresponde a la ruta. */
function atendidaPor(respuesta: Response | null, ruta: string) {
  const esperada = atiende(ruta);
  if (!CONVIVENCIA || esperada === null) return;
  expect(interfaz(respuesta), `${ruta} debía atenderla ${esperada}`).toBe(esperada);
}

async function abrir(page: Page, ruta: string) {
  atendidaPor(await page.goto(ruta), ruta);
}

/** Dirección de una consulta como la arma el formulario (n1…n6 y, opcional, el período). */
function direccion(periodo: Periodo = {}) {
  const parametros = new URLSearchParams(COMBINACION_CON_PREMIOS.map((n, i) => [`n${i + 1}`, dosDigitos(n)]));
  if (periodo.desde !== undefined) parametros.set("desde", periodo.desde);
  if (periodo.hasta !== undefined) parametros.set("hasta", periodo.hasta);
  return `${RUTA}?${parametros}`;
}

/** Completa la combinación con premios y el período en el formulario (las fechas que no se dan
 * quedan vacías) y pulsa "Simular". Devuelve la dirección a la que llevó el formulario. */
async function simular(page: Page, periodo: Periodo): Promise<URL> {
  for (const [i, n] of COMBINACION_CON_PREMIOS.entries()) await numero(page, i + 1).fill(dosDigitos(n));
  // D-27: un clic en cada fecha (como la persona que abre el calendario del navegador) no llama a
  // showPicker(); después se escribe la fecha.
  for (const campo of ["desde", "hasta"] as const) {
    await fecha(page, campo).click();
    await completarFechaNativa(fecha(page, campo), periodo[campo] ?? "");
  }
  const navegacion = page.waitForResponse(
    (r) => r.request().isNavigationRequest() && new URL(r.url()).pathname === RUTA,
  );
  await page.getByRole("button", { name: msg("sim.simular") }).click();
  const respuesta = await navegacion;
  await page.waitForURL((url) => url.pathname === RUTA && url.searchParams.has("n1"));
  const url = new URL(page.url());
  atendidaPor(respuesta, `${url.pathname}${url.search}`);
  await expect(resumen(page)).toBeVisible();
  return url;
}

/** Los renglones del listado (página visible): número de sorteo y fecha en AAAA-MM-DD. */
async function renglones(page: Page): Promise<Renglon[]> {
  const celdas = await tabla(page)
    .locator("tbody tr")
    .evaluateAll((trs) => trs.map((tr) => Array.from(tr.querySelectorAll("td"), (td) => td.textContent ?? "")));
  return celdas.map((c) => ({
    sorteo: Number((normalizar(c[COLUMNA.sorteo]).match(/\d+/) ?? ["0"])[0]),
    fecha: iso((c[COLUMNA.fecha].match(/\d{2}\/\d{2}\/\d{4}/) ?? [""])[0]),
  }));
}

/** "Sorteos considerados" del resumen, como número. */
async function sorteosConsiderados(page: Page): Promise<number> {
  return Number((await dato(page, msg("sim.dato_sorteos")).innerText()).replace(/\D/g, ""));
}

/** "del 01/02/2025 al 28/02/2025" → ["2025-02-01", "2025-02-28"]. */
async function periodoDelResumen(page: Page): Promise<[string, string]> {
  const texto = await dato(page, msg("sim.dato_periodo")).innerText();
  const [desde = "", hasta = ""] = texto.match(/\d{2}\/\d{2}\/\d{4}/g) ?? [];
  expect(texto.trim()).toBe(msg("sim.periodo_del_al", { desde, hasta }));
  return [iso(desde), iso(hasta)];
}

/** Ningún renglón fuera del período (ambos extremos incluidos). */
async function renglonesDentro(page: Page, desde: string, hasta: string) {
  const filas = await renglones(page);
  expect(filas.length, "el listado tiene renglones").toBeGreaterThan(0);
  for (const r of filas) {
    expect(r.fecha >= desde && r.fecha <= hasta, `N.º ${r.sorteo} (${r.fecha}) dentro de ${desde} a ${hasta}`).toBe(
      true,
    );
  }
  return filas;
}

async function revisar(page: Page, proyecto: string) {
  expect(await principalesVisibles(page), "'Simular' es el único principal").toBe(1);
  if (proyecto !== "sin-scripts") {
    await sinIncidenciasGraves(page); // axe necesita scripts
    expect(await llamadasAShowPicker(page), "D-27: ningún showPicker()").toBe(0);
  }
  await sinDesplazamientoHorizontal(page);
}

test.beforeEach(async ({ page }) => {
  await vigilarShowPicker(page);
});

test("'Período (opcional)' siempre desplegado, con las dos fechas del navegador en una fila desde 768 px", async ({
  page,
}, info) => {
  await abrir(page, RUTA);
  const grupo = page.getByRole("group", { name: msg("sim.periodo") });
  await expect(grupo).toBeVisible();
  await expect(grupo).toHaveAccessibleDescription(msg("sim.ayuda_periodo"));
  // Las dos fechas, dentro del grupo, vacías y como control del navegador.
  for (const rotulo of [msg("listado.fecha_desde"), msg("listado.fecha_hasta")]) {
    const control = grupo.getByLabel(rotulo, { exact: true });
    await expect(control).toHaveAttribute("type", "date");
    await expect(control).toHaveValue("");
  }
  const [desde, hasta] = [await fecha(page, "desde").boundingBox(), await fecha(page, "hasta").boundingBox()];
  if ((page.viewportSize()?.width ?? 0) >= 768) {
    expect(Math.abs(desde!.y - hasta!.y), "en la misma fila desde 768 px").toBeLessThanOrEqual(1);
    expect(hasta!.x).toBeGreaterThan(desde!.x);
  } else {
    expect(hasta!.y, "a 360 px, 'Fecha hasta' debajo de 'Fecha desde'").toBeGreaterThan(desde!.y + desde!.height - 1);
  }
  // La combinación va antes del período (debajo o, en la boleta ancha, a su derecha en la misma
  // fila; ui/simulacion.css) y "Simular" después de los dos (FR-002: un único envío).
  const combinacion = await page.getByRole("group", { name: msg("sim.combinacion") }).boundingBox();
  const boton = await page.getByRole("button", { name: msg("sim.simular") }).boundingBox();
  const caja = await grupo.boundingBox();
  const debajo = caja!.y >= combinacion!.y + combinacion!.height - 1;
  const aLaDerecha = Math.abs(caja!.y - combinacion!.y) <= 1 && caja!.x >= combinacion!.x + combinacion!.width - 1;
  expect(debajo || aLaDerecha, "el período, después de la combinación").toBe(true);
  expect(boton!.y).toBeGreaterThanOrEqual(combinacion!.y + combinacion!.height - 1);
  expect(boton!.y).toBeGreaterThanOrEqual(caja!.y + caja!.height - 1);
  await revisar(page, info.project.name);
});

test("'Fecha desde' y 'Fecha hasta' desde el formulario: solo los sorteos del período y el período en el resumen (AC-4.1)", async ({
  page,
}, info) => {
  const { desde, hasta, premios } = DATOS_006.serie;
  await abrir(page, RUTA);
  const url = await simular(page, { desde, hasta });
  // El formulario envía las dos fechas como AAAA-MM-DD, junto con la combinación (FR-002).
  expect(url.searchParams.get("desde")).toBe(desde);
  expect(url.searchParams.get("hasta")).toBe(hasta);
  await expect(fecha(page, "desde")).toHaveValue(desde);
  await expect(fecha(page, "hasta")).toHaveValue(hasta);

  await expect(dato(page, msg("sim.dato_periodo"))).toHaveText(
    msg("sim.periodo_del_al", { desde: fechaAr(desde), hasta: fechaAr(hasta) }),
  );
  expect(await sorteosConsiderados(page), "Sorteos considerados del período").toBe(SERIE.sorteos);
  await expect(dato(page, msg("sim.dato_premios"))).toContainText(new RegExp(`^\\s*${premios}\\b`));
  await renglonesDentro(page, desde, hasta);
  await revisar(page, info.project.name);

  // La misma consulta escrita en la dirección con dd/mm/aaaa: el mismo resultado y las fechas en
  // los campos (T041).
  const desdeElFormulario = await page.locator("main").innerText();
  await abrir(page, direccion({ desde: fechaAr(desde), hasta: fechaAr(hasta) }));
  await expect(fecha(page, "desde")).toHaveValue(desde);
  await expect(fecha(page, "hasta")).toHaveValue(hasta);
  expect(await page.locator("main").innerText(), "el mismo resultado que con el formulario").toBe(desdeElFormulario);
});

test("solo 'Fecha desde' llega al sorteo más reciente y solo 'Fecha hasta' parte del más antiguo (AC-4.2, AC-4.3)", async ({
  page,
}, info) => {
  const { desde, hasta } = DATOS_006.serie;
  // AC-4.3: sin período, el resumen muestra el histórico completo; sus extremos son la referencia.
  await abrir(page, direccion());
  const [primero, ultimo] = await periodoDelResumen(page);
  const total = await sorteosConsiderados(page);
  expect(primero < desde && ultimo > hasta, "el histórico abarca la serie de febrero de 2025").toBe(true);

  // Solo "Fecha desde": desde esa fecha hasta el sorteo más reciente publicado.
  await abrir(page, RUTA);
  let url = await simular(page, { desde });
  expect(url.searchParams.get("hasta") ?? "", "'Fecha hasta' vacía").toBe("");
  await expect(fecha(page, "desde")).toHaveValue(desde);
  await expect(fecha(page, "hasta")).toHaveValue("");
  expect(await periodoDelResumen(page)).toEqual([desde, ultimo]);
  const conDesde = await sorteosConsiderados(page);
  await renglonesDentro(page, desde, ultimo);
  await revisar(page, info.project.name);

  // Solo "Fecha hasta": desde el sorteo más antiguo publicado hasta esa fecha.
  await abrir(page, RUTA);
  url = await simular(page, { hasta });
  expect(url.searchParams.get("desde") ?? "", "'Fecha desde' vacía").toBe("");
  await expect(fecha(page, "desde")).toHaveValue("");
  await expect(fecha(page, "hasta")).toHaveValue(hasta);
  expect(await periodoDelResumen(page)).toEqual([primero, hasta]);
  const conHasta = await sorteosConsiderados(page);
  await renglonesDentro(page, primero, hasta);

  // Los dos períodos abiertos cubren el histórico y solo se superponen en la serie de febrero.
  expect(conDesde + conHasta, "desde + hasta = histórico + los sorteos de febrero de 2025").toBe(total + SERIE.sorteos);
});

test("un período sin sorteos publicados: 0 sorteos considerados y ningún listado (AC-4.4)", async ({ page }, info) => {
  const { desde, hasta } = SIN_SORTEOS;
  await abrir(page, RUTA);
  await simular(page, { desde, hasta });
  await expect(dato(page, msg("sim.dato_periodo"))).toHaveText(
    msg("sim.periodo_del_al", { desde: fechaAr(desde), hasta: fechaAr(hasta) }),
  );
  await expect(dato(page, msg("sim.dato_sorteos"))).toHaveText(/^\s*0\s*$/);
  await expect(vacio(page).getByRole("heading", { level: 3 })).toHaveText(msg("sim.sin_informacion"));
  await expect(vacio(page).getByRole("link")).toHaveCount(0); // sin acción
  await expect(tabla(page)).toHaveCount(0);
  await expect(page.locator("main").getByRole("alert")).toHaveCount(0); // no es un error
  await revisar(page, info.project.name);
});

for (const caso of [
  {
    nombre: "'Fecha desde' y 'Fecha hasta' el día del primer sorteo",
    periodo: { desde: SERIE.primero.fecha, hasta: SERIE.primero.fecha },
    sorteos: [SERIE.primero.sorteo],
  },
  {
    nombre: "'Fecha desde' y 'Fecha hasta' el día del último sorteo",
    periodo: { desde: SERIE.ultimo.fecha, hasta: SERIE.ultimo.fecha },
    sorteos: [SERIE.ultimo.sorteo],
  },
]) {
  test(`${caso.nombre}: ese sorteo se considera (AC-4.5)`, async ({ page }, info) => {
    await abrir(page, RUTA);
    await simular(page, caso.periodo);
    expect(await sorteosConsiderados(page)).toBe(1);
    const filas = await renglonesDentro(page, caso.periodo.desde, caso.periodo.hasta);
    expect([...new Set(filas.map((r) => r.sorteo))]).toEqual(caso.sorteos);
    await revisar(page, info.project.name);
  });
}

test("los extremos se incluyen: del primero al último sorteo de la serie, todos; un día adentro, dos menos (AC-4.5)", async ({
  page,
}) => {
  await abrir(page, RUTA);
  await simular(page, { desde: SERIE.primero.fecha, hasta: SERIE.ultimo.fecha });
  expect(await sorteosConsiderados(page), "con los dos extremos en días de sorteo").toBe(SERIE.sorteos);
  const filas = await renglonesDentro(page, SERIE.primero.fecha, SERIE.ultimo.fecha);
  expect(filas[0].sorteo, "el más reciente primero: el del extremo 'Fecha hasta'").toBe(SERIE.ultimo.sorteo);

  const sumarDias = (dia: string, dias: number) => {
    const d = new Date(`${dia}T12:00:00Z`);
    d.setUTCDate(d.getUTCDate() + dias);
    return d.toISOString().slice(0, 10);
  };
  await abrir(page, RUTA);
  await simular(page, { desde: sumarDias(SERIE.primero.fecha, 1), hasta: sumarDias(SERIE.ultimo.fecha, -1) });
  expect(await sorteosConsiderados(page), "sin los sorteos de los extremos").toBe(SERIE.sorteos - 2);
});

test("sin combinación, las fechas de la dirección no se cargan en el formulario (AC-1.10)", async ({ page }) => {
  await abrir(page, `${RUTA}?desde=${SIN_SORTEOS.desde}&hasta=${SIN_SORTEOS.hasta}`);
  await expect(fecha(page, "desde")).toHaveValue("");
  await expect(fecha(page, "hasta")).toHaveValue("");
  await expect(resumen(page)).toHaveCount(0);
  await expect(page.locator("main").getByRole("alert")).toHaveCount(0);
});
