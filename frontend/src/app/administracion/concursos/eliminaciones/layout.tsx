/**
 * [004] R-27: [004] HU-10: el sondeo del avance de la eliminación (y del lote) usa TanStack Query (cargado solo en estas páginas, como
 * las cargas y las extracciones; [003] R-24).
 */
import type { ReactNode } from "react";

import { ProveedorConsultas } from "../../extracciones/_componentes/proveedor-consultas";

export default function Layout({ children }: { children: ReactNode }) {
  return <ProveedorConsultas>{children}</ProveedorConsultas>;
}
