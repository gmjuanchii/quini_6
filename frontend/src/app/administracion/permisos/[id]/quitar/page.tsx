/**
 * "Quitar permiso" en Next.js ([004] AC-4.4, FR-027; [005] HU-03, T067): la página aparte, como
 * `templates/cuentas/permisos_quitar.html`: ruta, "Volver" y la Confirmacion. Funciona sin scripts.
 */
import type { Metadata } from "next";

import { PageHeader } from "@/components/page-header";
import { msg } from "@/lib/mensajes";

import { ConfirmacionQuitar, cuentaAQuitar, NIVELES_QUITAR } from "../../_componentes/quitar";

export const metadata: Metadata = { title: msg("permisos.quitar") };

export default async function QuitarPermiso({ params }: { params: Promise<{ id: string }> }) {
  const cuenta = await cuentaAQuitar((await params).id);
  return (
    <>
      <PageHeader niveles={NIVELES_QUITAR} conTitulo={false} />
      <ConfirmacionQuitar cuenta={cuenta} />
    </>
  );
}
