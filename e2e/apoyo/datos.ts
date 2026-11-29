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
 * [004] T132: sorteos de la ampliación (HU-06 a HU-09) que deja `preparar_e2e`, del 3100 al 3219
 * (2023 y 2024; ninguno publica números). Los casos especiales son los últimos (quickstart § 7).
 */
export const SORTEOS_AMPLIACION = {
  primero: 3100,
  total: 120,
  observado: 3213,
  sinFuente: 3214,
  perdida: 3215,
  mismosNumeros: 3216,
  sinCorroborar: 3217,
  listo: 3218,
  borradorSinJugadas: 3219,
} as const;
