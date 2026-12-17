// [003] R-23, T097: vuelve a preparar la base E2E desde un guion (por ejemplo, vacía para HU-08).
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import type { FullConfig, TestInfo } from "@playwright/test";

export function prepararDatos(config: FullConfig, opciones: { vacio?: boolean } = {}) {
  const { entornoDjango, python, raiz } = config.metadata as {
    entornoDjango: Record<string, string>;
    python: string;
    raiz: string;
  };
  const argumentos = ["manage.py", "preparar_e2e", ...(opciones.vacio ? ["--vacio"] : [])];
  execFileSync(python, argumentos, { cwd: raiz, env: { ...process.env, ...entornoDjango }, stdio: "ignore" });
}

// [004] T060: rutas de la carga y archivos de muestra que escribe preparar_e2e (quickstart § 1).
export const RUTAS_004 = {
  administracion: "/administracion/",
  sorteos: "/administracion/concursos/",
  cargas: "/administracion/cargas/",
  extracciones: "/administracion/extracciones/",
  permisos: "/administracion/permisos/",
  manual: "/administracion/concursos/nuevo/",
} as const;

/** Cuentas de los guiones de 004: dos administradores y una cuenta común (contracts/comandos.md). */
export const CUENTAS_004 = { admin1: "admin", admin2: "admin2", comun: "usuaria" } as const;

/** Ruta en disco de un archivo de muestra de `e2e/datos/cargas/`. */
export function archivoCarga(info: TestInfo, nombre: string): string {
  const { raiz } = info.config.metadata as { raiz: string };
  return resolve(raiz, "e2e", "datos", "cargas", nombre);
}

/**
 * [004] T132, [005] T011: sorteos de la ampliación que deja `preparar_e2e`, del 3100 al 3210 (2023 y
 * 2024): los 105 primeros con todos sus bloques publicados y, al final, los casos especiales
 * (quickstart § 7). El "observado" de [004] es ahora `DATOS_005.sorteos.observado`.
 */
export const SORTEOS_AMPLIACION = {
  primero: 3100,
  total: 111,
  publicados: 105,
  sinFuente: 3205,
  perdida: 3206,
  mismosNumeros: 3207,
  sinCorroborar: 3208,
  listo: 3209,
  borradorSinJugadas: 3210,
} as const;

/**
 * [005] T011: totales y casos de la spec 005 que deja `preparar_e2e` (su docstring cita el ID que
 * usa cada uno). `totalPublico` = filas de "Todos los sorteos" (todos los sorteos, con o sin
 * resultados); `listos` y `conErrores` = sorteos en esas situaciones de revisión en todo el
 * conjunto (HU-11). tests/integration/test_preparar_e2e.py verifica `totalPublico`.
 */
export const DATOS_005 = {
  totalPublico: 163, // [006] T014: + 26 sorteos de DATOS_006
  listos: 3,
  conErrores: 2,
  sorteos: {
    parcial: 3230, // AC-5.5: 7 de 9 bloques publicados · 2 sin cargar
    observado: 3231, // AC-5.5: 5 de 9 · 3 sin cargar · 1 observado (Con errores bloqueantes)
    correccion: 3232, // AC-1.6: corrección en preparación (Listo para publicar)
    sinModalidades: 3233, // AC-6.9
    unaJugada: 3319, // AC-1.3, AC-1.4: 1 jugada de usuarios, con 1 acierto en Primer Sorteo
    sinResultados: 3320, // auditoría § 10: jugada editable y eliminable; historial vacío (AC-6.9)
  },
  /** AC-1.4: Siempre Sale en este período tiene exactamente 1 sorteo sin información. */
  periodoUnHueco: { modalidad: "SIEMPRE_SALE", desde: "2022-06-01", hasta: "2022-06-10" },
} as const;

/**
 * [006] T014 (quickstart § 3.B): combinaciones de la simulación. `COMBINACION_CON_PREMIOS` tiene
 * Tercer Premio en Primer Sorteo y en La Segunda de cada sorteo de la serie (3270 a 3281, febrero
 * de 2025); `COMBINACION_SIN_PREMIOS` no tiene premio en ningún sorteo publicado (AC-1.5).
 */
export const COMBINACION_CON_PREMIOS = [3, 7, 11, 15, 28, 42] as const;
export const COMBINACION_SIN_PREMIOS = [0, 9, 18, 27, 36, 45] as const;

/**
 * [006] T014: un sorteo por regla de HU-02 con la combinación que la prueba, y lo que se espera al
 * simularla, mirando solo los renglones de ese sorteo (la combinación puede acertar en otros). Todos
 * de 2025 (del 02/01 al 26/01) salvo `primerPremio2015`. Ojo: admin-sorteos.spec.ts crea y
 * publica en la misma base un sorteo del 15/01/2025 (número al azar entre 5000 y 8999), así que
 * "Sorteos considerados" en enero de 2025 puede variar según el orden de los guiones: no contar
 * sorteos de enero de 2025.
 * tests/integration/test_006_preparar_e2e.py comprueba cada caso con `comparar_jugada` y que los
 * números de aquí sean los de preparar_e2e.
 */
export const DATOS_006 = {
  /** AC-5.1: con `COMBINACION_CON_PREMIOS` en este período, 24 premios (2 páginas) y ningún pendiente. */
  serie: { desde: "2025-02-01", hasta: "2025-02-28", premios: 24 },
  /** AC-2.15: jugada de "usuaria" en el sorteo de `primerPremio2015`, registrada antes de publicar. */
  jugada2015: { perfil: "usuaria", sorteo: 2240 },
  /** [006] T042 (HU-04): períodos de `006-hu04-periodo`. `serie`: el primero y el último sorteo de
   * `DATOS_006.serie` (uno cada dos días desde el 01/02/2025), los únicos publicados de febrero de
   * 2025. `sinSorteos`: el ejemplo de AC-4.1, sin ningún sorteo publicado en preparar_e2e (los
   * publicados son de 2015 y desde 2022; `--sorteos N`, que agrega de 2010 a 2021, no se usa en
   * los guiones). */
  periodos: {
    serie: {
      sorteos: 12,
      primero: { sorteo: 3270, fecha: "2025-02-01" },
      ultimo: { sorteo: 3281, fecha: "2025-02-23" },
    },
    sinSorteos: { desde: "2020-01-01", hasta: "2021-12-31" },
  },
  reglas: {
    // AC-2.1 (desde T031, RN-11): Primer Sorteo, 6 aciertos, "Primer Premio", $ 250.000.000,00.
    primerPremio2015: { sorteo: 2240, combinacion: [1, 5, 14, 22, 33, 40] },
    // AC-2.2: 5 aciertos en Revancha → ningún renglón.
    revanchaCinco: { sorteo: 3240, combinacion: [2, 8, 13, 21, 30, 39] },
    // AC-2.3: 3 aciertos en Primer Sorteo y 3 en La Segunda → ningún renglón.
    tresMasTres: { sorteo: 3241, combinacion: [5, 12, 20, 29, 35, 41] },
    // AC-2.4: dos renglones: Primer Sorteo "Tercer Premio" ($ 9.500,00) y La Segunda "Segundo Premio" ($ 1.250.000,00).
    dosModalidades: { sorteo: 3242, combinacion: [4, 10, 19, 26, 33, 38] },
    // AC-2.5: dos renglones con "Información de premios pendiente de publicación": Primer Sorteo
    // "Primer Premio" (importe no disponible) y La Segunda "Tercer Premio" (premios sin publicar).
    importePendiente: { sorteo: 3243, combinacion: [6, 14, 23, 31, 37, 43] },
    // AC-2.6: la combinación sale entera en La Segunda y Revancha, en Borrador → ningún renglón.
    borrador: { sorteo: 3244, combinacion: [8, 16, 24, 32, 40, 44] },
    // AC-2.7: Primer Sorteo "Primer Premio" ($ 250.000.000,00) con "Información en revisión".
    enRevision: { sorteo: 3245, combinacion: [7, 13, 22, 30, 38, 41] },
    // AC-2.8: 6 aciertos en el conjunto de Premio Extra, pero La Segunda sin publicar → ningún renglón.
    extraIncompleto: { sorteo: 3246, combinacion: [1, 11, 21, 31, 41, 44] },
    // AC-2.9: un renglón de Premio Extra, 6 aciertos, "(6 aciertos)", $ 4.500.000,00.
    extraRepartido: { sorteo: 3247, combinacion: [2, 12, 22, 32, 42, 43] },
    // AC-2.10: Revancha "Premio Revancha" ($ 80.000.000,00) y ningún renglón de Premio Extra.
    revanchaConExtra: { sorteo: 3248, combinacion: [3, 14, 25, 30, 35, 40] },
    // AC-2.11: Siempre Sale, 5 aciertos, "(5 aciertos)", $ 4.500.000,00 (ganadora de 5).
    siempreSaleCinco: { sorteo: 3249, combinacion: [6, 13, 20, 29, 34, 39] },
    // AC-2.11: la misma combinación y 5 aciertos con ganadora de 6 → ningún renglón.
    siempreSaleGanadoraSeis: { sorteo: 3250, combinacion: [6, 13, 20, 29, 34, 39] },
    // AC-2.12, RN-13: 3 aciertos en Siempre Sale sin categoría ganadora → ningún renglón y 1 pendiente.
    siempreSaleSinGanadora: { sorteo: 3251, combinacion: [5, 10, 16, 23, 31, 38] },
    // AC-2.14, RN-12: 6 aciertos con el Primer Premio vacante (0 ganadores, $ 0,00) → ningún renglón.
    vacante: { sorteo: 3252, combinacion: [8, 17, 26, 35, 41, 44] },
  },
} as const;
