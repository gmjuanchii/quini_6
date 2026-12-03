/**
 * ListaDatos ([005] RN-08, AC-6.1, AC-6.4, contracts/componentes.md § 1): componente de servidor con
 * el mismo marcado que `templates/ui/_lista_datos.html`. `<dl>` con un par por dato; `enLinea`
 * separa los pares con un "·" que pone el CSS (no se lee); `usuario` marca contenido escrito por
 * personas (pasa de línea donde haga falta).
 */
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export type Dato = { rotulo: string; valor: ReactNode; usuario?: boolean };

export function ListaDatos({ datos, enLinea = false }: { datos: Dato[]; enLinea?: boolean }) {
  return (
    <dl className={cn("lista-datos", enLinea && "lista-datos--en-linea")} data-lista-datos="">
      {datos.map((d) => (
        <div key={d.rotulo} className="lista-datos__par">
          <dt>{d.rotulo}</dt>
          <dd className={d.usuario ? "contenido-usuario" : undefined}>{d.valor}</dd>
        </div>
      ))}
    </dl>
  );
}
