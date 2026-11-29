/**
 * "Quitar permiso" como diálogo ([004] T106; [003] AC-2.3, R-18): ruta interceptada que, al elegir
 * "Quitar permiso" en el menú ⋮ con scripts, muestra la confirmación sobre la pantalla. Abrir la
 * dirección directamente muestra la página aparte.
 */
import { ConfirmDialog } from "@/components/confirm-dialog";
import { msg } from "@/lib/mensajes";

import { CuerpoQuitar, cuentaAQuitar, textoQuitar } from "../../../_componentes/quitar";

export default async function DialogoQuitar({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const cuenta = await cuentaAQuitar(id);
  return (
    <ConfirmDialog titulo={msg("permisos.quitar")} texto={textoQuitar(cuenta)}>
      <CuerpoQuitar cuenta={cuenta} />
    </ConfirmDialog>
  );
}
