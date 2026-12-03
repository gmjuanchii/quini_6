"use client";

/**
 * ConfirmDialog ([003] AC-2.3 a AC-2.5, FR-008, FR-009; [005] AC-3.5, FR-012, CHK027): AlertDialog
 * de shadcn/ui (`role="alertdialog"`) que muestra la `Confirmacion` **ya dibujada en el servidor**
 * y recibida como `children`: este componente de cliente no la importa, así la página aparte (sin
 * scripts) y el diálogo tienen el mismo contenido. El `h1` de la confirmación (`#confirmacion-titulo`)
 * nombra el diálogo. Foco inicial en "Cancelar" (`[data-cancelar]`); Escape, "Cancelar" o clic
 * afuera cierran sin efecto y el foco vuelve al botón ⋮ que lo abrió. El desplazamiento queda
 * contenido en el diálogo (`overscroll-behavior: contain`).
 */
import { useRouter } from "next/navigation";
import type { ReactNode } from "react";

import { devolverFocoAlMenu } from "@/components/action-menu";
import { AlertDialog, AlertDialogContent, AlertDialogTitle } from "@/components/ui/alert-dialog";

/** Id del título que dibuja `Confirmacion` (templates/ui/_confirmacion.html usa el mismo). */
const TITULO = "confirmacion-titulo";

export function ConfirmDialog({ children }: { children: ReactNode }) {
  const router = useRouter();
  const cerrar = () => {
    router.back();
    devolverFocoAlMenu(); // AC-2.3: el foco vuelve al botón ⋮ de origen
  };
  return (
    <AlertDialog defaultOpen onOpenChange={(abierto) => !abierto && cerrar()}>
      <AlertDialogContent
        aria-labelledby={TITULO}
        aria-describedby={undefined}
        className="max-h-[calc(100dvh-2rem)] max-w-confirmacion overflow-y-auto overscroll-contain border-0 bg-transparent p-0 shadow-2 sm:max-w-confirmacion"
        onClickCapture={(e) => {
          // "Cancelar" es un enlace (sin scripts, vuelve a la pantalla anterior); aquí solo cierra.
          if ((e.target as HTMLElement).closest("[data-cancelar]")) {
            e.preventDefault();
            cerrar();
          }
        }}
        onOpenAutoFocus={(e) => {
          e.preventDefault();
          (e.currentTarget as HTMLElement).querySelector<HTMLElement>("[data-cancelar]")?.focus();
        }}
      >
        {/* Radix exige su título: el visible es el h1 de la confirmación (aria-labelledby). */}
        <AlertDialogTitle hidden>{""}</AlertDialogTitle>
        {children}
      </AlertDialogContent>
    </AlertDialog>
  );
}
