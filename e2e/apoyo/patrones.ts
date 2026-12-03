// [005] R-12, R-13, R-18, T009: comprobaciones comunes de los patrones de pantalla (ui/patrones.md).
//
// Miden lo que ve la persona (geometría y estilos calculados), no el marcado: así detectan defectos
// como el formulario de premios roto (UX-FOR-01), que las búsquedas por etiqueta no ven.
import { expect, type Page } from "@playwright/test";

/** Botón principal: `data-variante="principal"` en `Button` y en `{% clases 'boton' %}` (R-12). */
const PRINCIPAL = '[data-variante="principal"]';

/**
 * RN-01: como mucho un botón principal visible por pantalla, fuera del encabezado global. Con
 * `porSeccion`, como mucho uno por cada elemento que coincide con el selector (por ejemplo, cada
 * bloque del panel del sorteo, `[data-bloque]`). Devuelve la cantidad total.
 */
export async function principalesVisibles(page: Page, opciones: { porSeccion?: string } = {}): Promise<number> {
  const conteo = await page.evaluate(
    ({ principal, porSeccion }) => {
      const visible = (e: Element) => {
        const r = e.getBoundingClientRect();
        return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== "hidden";
      };
      const fueraDelEncabezado = (e: Element) => !e.closest("body > header");
      const todos = Array.from(document.querySelectorAll(principal)).filter(
        (e) => visible(e) && fueraDelEncabezado(e),
      );
      const secciones = porSeccion
        ? Array.from(document.querySelectorAll(porSeccion)).map(
            (s) => todos.filter((e) => s.contains(e)).length,
          )
        : [];
      return { total: todos.length, secciones };
    },
    { principal: PRINCIPAL, porSeccion: opciones.porSeccion ?? null },
  );
  if (opciones.porSeccion) {
    expect(
      conteo.secciones.filter((n) => n > 1),
      `Secciones "${opciones.porSeccion}" con más de un botón principal`,
    ).toEqual([]);
  } else {
    expect(conteo.total, "Botones principales visibles en la pantalla (RN-01)").toBeLessThanOrEqual(1);
  }
  return conteo.total;
}

/** RN-01: a 360 px, el botón principal ocupa el ancho de su contenedor (± 1 px). */
export async function principalATodoElAncho(page: Page) {
  const medidas = await page.evaluate((principal) => {
    return Array.from(document.querySelectorAll(principal))
      .filter((e) => !e.closest("body > header") && e.getBoundingClientRect().width > 0)
      .map((e) => {
        const contenedor = e.parentElement as HTMLElement;
        const estilo = getComputedStyle(contenedor);
        const interior =
          contenedor.clientWidth - parseFloat(estilo.paddingLeft) - parseFloat(estilo.paddingRight);
        return { texto: (e.textContent ?? "").trim(), ancho: e.getBoundingClientRect().width, interior };
      });
  }, PRINCIPAL);
  for (const m of medidas) {
    expect(Math.abs(m.ancho - m.interior), `"${m.texto}" a todo el ancho`).toBeLessThanOrEqual(1);
  }
}

/**
 * FR-006: a 360 px, todo control visible mide al menos 44 px de alto; los enlaces dentro de un
 * párrafo y los de la ruta de navegación, al menos 24 px (WCAG 2.5.8).
 */
export async function objetivosMinimos(page: Page) {
  const chicos = await page.evaluate(() => {
    const controles = document.querySelectorAll(
      'main a, main button, main summary, main select, main input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]), main [role="button"], body > header a, body > header button, body > header summary',
    );
    const resultado: string[] = [];
    for (const e of Array.from(controles)) {
      const r = e.getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || getComputedStyle(e).visibility === "hidden") continue;
      // Controles que se dibujan con su etiqueta (casillas de la grilla de números): cuenta la etiqueta.
      if (e.closest(".visualmente-oculto")) continue;
      const enTexto = e.tagName === "A" && Boolean(e.closest("p, li:not(nav li), dd, td"));
      const enRuta = Boolean(e.closest('nav[aria-label="Ruta de navegación"]'));
      const minimo = enTexto || enRuta ? 24 : 44;
      if (Math.round(r.height) < minimo) {
        const nombre = (e.getAttribute("aria-label") ?? e.textContent ?? e.tagName).replace(/\s+/g, " ").trim();
        resultado.push(`${nombre} (${Math.round(r.height)} px < ${minimo})`);
      }
    }
    return resultado;
  });
  expect(chicos, "Controles por debajo del objetivo mínimo (FR-006)").toEqual([]);
}

/**
 * FR-002, AC-1.2: ninguna palabra partida en dos líneas. Pasar de línea entre palabras está
 * permitido (un encabezado de dos líneas es válido); se mide cada palabra con un Range: si sus
 * fragmentos quedan en filas distintas, la palabra se partió. Por defecto, los enlaces de la
 * navegación, los encabezados de tabla, las insignias y los botones.
 */
export async function palabrasSinPartir(
  page: Page,
  selectores = "body > header nav a, th, .insignia, [data-variante]",
) {
  const partidas = await page.evaluate((selector) => {
    const resultado: string[] = [];
    for (const e of Array.from(document.querySelectorAll<HTMLElement>(selector))) {
      if (e.getBoundingClientRect().height === 0) continue;
      const caminante = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
      for (let nodo = caminante.nextNode(); nodo; nodo = caminante.nextNode()) {
        const texto = nodo.textContent ?? "";
        for (const m of texto.matchAll(/\S+/g)) {
          const rango = document.createRange();
          rango.setStart(nodo, m.index ?? 0);
          rango.setEnd(nodo, (m.index ?? 0) + m[0].length);
          const filas = new Set(Array.from(rango.getClientRects()).map((r) => Math.round(r.top)));
          if (filas.size > 1) resultado.push(`"${m[0]}" en "${(e.textContent ?? "").replace(/\s+/g, " ").trim()}"`);
        }
      }
    }
    return resultado;
  }, selectores);
  expect(partidas, "Palabras partidas en dos líneas (FR-002)").toEqual([]);
}

/** Abre la primera jugada de la sesión que ya se compara con números publicados. */
export async function abrirJugadaComparada(page: Page) {
  await page.goto("/mis-jugadas/");
  const rutas = await page
    .locator('main tbody td:first-child a[href^="/mis-jugadas/"]')
    .evaluateAll((es) => es.map((e) => (e as HTMLAnchorElement).pathname));
  for (const ruta of rutas) {
    await page.goto(ruta);
    if (await page.locator("main .comparacion__bloque .numeros").count()) return;
  }
  throw new Error("Ninguna jugada con comparación publicada");
}
