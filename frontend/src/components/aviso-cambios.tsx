"use client";
/**
 * AvisoCambios ([005] AC-4.7, FR-028, R-23): envuelve un formulario de datos oficiales o de jugada.
 * Con el primer cambio queda "modificado": el navegador pide confirmar antes de cerrar o recargar
 * (`beforeunload`) y, al seguir un enlace interno, la confirmación nativa con `mensaje` (la guarda del
 * escucha compartido, que decide antes que `IndicadorNavegacion`). Enviar el formulario o pulsar
 * "Cancelar" (`data-cancelar`) no avisan. Sin scripts no existe: el formulario funciona igual.
 * Equivalente en Django: `static/js/aviso-cambios.js` (`data-aviso-cambios`).
 */
import { useEffect, useRef, type ReactNode } from "react";

import { registrarGuarda } from "@/lib/navegacion-cliente";

export function AvisoCambios({ mensaje, children }: { mensaje: string; children: ReactNode }) {
  const contenedor = useRef<HTMLDivElement>(null);
  const modificado = useRef(false);

  useEffect(() => {
    const raiz = contenedor.current;
    if (!raiz) return;
    const marcar = () => {
      modificado.current = true;
    };
    const desmarcar = () => {
      modificado.current = false;
    };
    // Sin conexión el formulario no se envía (useSinConexion): los cambios siguen sin guardar.
    const alEnviar = () => {
      if (navigator.onLine) desmarcar();
    };
    const esCancelar = (evento: Event) =>
      Boolean((evento.target as Element | null)?.closest?.("[data-cancelar]")) &&
      raiz.contains(evento.target as Node);
    const alCancelar = (evento: Event) => {
      if (esCancelar(evento)) desmarcar();
    };
    const antesDeSalir = (evento: BeforeUnloadEvent) => {
      if (!modificado.current) return;
      evento.preventDefault();
      evento.returnValue = ""; // navegadores que todavía lo exigen
    };
    raiz.addEventListener("input", marcar);
    raiz.addEventListener("submit", alEnviar);
    raiz.addEventListener("click", alCancelar, true);
    window.addEventListener("beforeunload", antesDeSalir);
    // "Cancelar" sale sin preguntar; el escucha compartido corre antes que el del contenedor.
    const quitarGuarda = registrarGuarda(
      (evento) => !modificado.current || esCancelar(evento) || window.confirm(mensaje),
    );
    return () => {
      raiz.removeEventListener("input", marcar);
      raiz.removeEventListener("submit", alEnviar);
      raiz.removeEventListener("click", alCancelar, true);
      window.removeEventListener("beforeunload", antesDeSalir);
      quitarGuarda();
    };
  }, [mensaje]);

  return (
    <div ref={contenedor} data-aviso-cambios="">
      {children}
    </div>
  );
}
