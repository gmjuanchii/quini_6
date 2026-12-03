/**
 * "Quitar permiso" como diálogo ([004] T106; [003] AC-2.3, R-18; [005] AC-3.5, FR-012): ruta
 * interceptada que, al elegir "Quitar permiso" en el menú ⋮ con scripts, muestra sobre la pantalla
 * la misma Confirmacion de la página aparte, dibujada aquí en el servidor y pasada como `children`.
 */
import { ConfirmDialog } from "@/components/confirm-dialog";

import { ConfirmacionQuitar, cuentaAQuitar } from "../../../_componentes/quitar";

export default async function DialogoQuitar({ params }: { params: Promise<{ id: string }> }) {
  const cuenta = await cuentaAQuitar((await params).id);
  return (
    <ConfirmDialog>
      <ConfirmacionQuitar cuenta={cuenta} />
    </ConfirmDialog>
  );
}
