/**
 * Eliminar extracción como diálogo ([003] AC-2.3 a AC-2.5, R-18; [005] AC-3.5, FR-012): ruta
 * interceptada que, al elegir "Eliminar" en el menú ⋮ con scripts, muestra sobre el listado la
 * misma Confirmacion de `[id]/eliminar/`, dibujada aquí en el servidor y pasada como `children`.
 */
import { ConfirmDialog } from "@/components/confirm-dialog";

import { ConfirmacionEliminar, extraccionAEliminar } from "../../../_componentes/eliminar";

export default async function DialogoEliminar({ params }: { params: Promise<{ id: string }> }) {
  const e = await extraccionAEliminar((await params).id);
  return (
    <ConfirmDialog>
      <ConfirmacionEliminar e={e} />
    </ConfirmDialog>
  );
}
