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
  totalPublico: 137,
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
