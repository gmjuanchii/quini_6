// [004] T060, R-07: el trabajador de las cargas, una vuelta (`procesar_cargas --una-vez`), con la
// misma base y el mismo entorno que el servidor del guion (`webServer` solo levanta `runserver`).
import { execFileSync } from "node:child_process";
import type { TestInfo } from "@playwright/test";

export function procesarCargas(info: TestInfo): string {
  const { entornoDjango, python, raiz } = info.config.metadata as {
    entornoDjango: Record<string, string>;
    python: string;
    raiz: string;
  };
  return execFileSync(python, ["manage.py", "procesar_cargas", "--una-vez"], {
    cwd: raiz,
    env: { ...process.env, ...entornoDjango },
    encoding: "utf8",
  });
}
