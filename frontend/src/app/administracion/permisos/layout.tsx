/**
 * Segmento de "Administrar permisos" ([004] T106; [003] R-18): recibe el slot `modal`, donde la ruta
 * interceptada `(.)[id]/quitar` muestra la confirmación como diálogo sobre la pantalla.
 */
import type { ReactNode } from "react";

export default function LayoutPermisos({
  children,
  modal,
}: {
  children: ReactNode;
  modal: ReactNode;
}) {
  return (
    <>
      {children}
      {modal}
    </>
  );
}
