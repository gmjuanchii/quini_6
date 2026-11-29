/**
 * Segmento de "Cargar sorteo" ([004] R-07; [003] R-10, R-24): TanStack Query solo aquí, donde está el
 * avance en vivo de una carga En curso (el mismo proveedor que la Extracción histórica).
 */
import type { ReactNode } from "react";

import { ProveedorConsultas } from "../extracciones/_componentes/proveedor-consultas";

export default function LayoutCargas({ children }: { children: ReactNode }) {
  return <ProveedorConsultas>{children}</ProveedorConsultas>;
}
