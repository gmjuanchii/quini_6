/**
 * Grilla decorativa del talón (46 casilleros, como la boleta; sin números: RN-47): los 6 lugares
 * destacados son los mismos que `CASILLEROS_TALON` de cuentas/views.py. En Ingresar van marcados;
 * en Crear cuenta son los huecos que se marcan al cumplir los requisitos de la contraseña.
 */
const DESTACADOS = new Set([4, 11, 19, 26, 33, 41]);

export const CASILLEROS = Array.from({ length: 46 }, (_, i) => DESTACADOS.has(i));
