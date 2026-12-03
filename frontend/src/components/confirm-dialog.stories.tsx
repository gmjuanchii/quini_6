// [003] contracts/componentes.md; [005] AC-3.5, T065: ConfirmDialog con la Confirmacion recibida
// como children (la misma de la página aparte), con "Cancelar" secundario y el foco inicial.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { Confirmacion } from "./confirmacion";
import { ConfirmDialog } from "./confirm-dialog";

const meta = {
  title: "Componentes/ConfirmDialog",
  component: ConfirmDialog,
  parameters: { nextjs: { appDirectory: true } },
  args: {
    children: (
      <Confirmacion
        titulo={msg("ext.eliminar_pregunta", { fecha_hora: "21/11/2026 12:15" })}
        datos={[
          { rotulo: msg("rot.ejecutada_por"), valor: "admin@prueba.local", usuario: true },
          {
            rotulo: msg("rot.periodo_consultado"),
            valor: msg("rot.periodo_rango", { desde: "01/11/2026", hasta: "15/11/2026" }),
          },
        ]}
        consecuencia={{
          variante: "danger",
          texto: msg("ext.eliminar_confirmar", { desde: "01/11/2026", hasta: "15/11/2026" }),
          detalle: msg("ext.eliminar_consecuencias"),
        }}
        accion={{ texto: msg("ext.eliminar"), variante: "destructivo", icono: "trash-2" }}
        cancelar="#"
        accionFormulario="#"
      />
    ),
  },
} satisfies Meta<typeof ConfirmDialog>;
export default meta;
export const Abierto: StoryObj<typeof meta> = {};

/** Quitar permiso: reversible, aviso informativo. */
export const QuitarPermiso: StoryObj<typeof meta> = {
  args: {
    children: (
      <Confirmacion
        titulo={msg("permisos.confirmar_quitar", { correo: "otra@prueba.local" })}
        datos={[{ rotulo: msg("permisos.col_cuenta"), valor: "otra@prueba.local", usuario: true }]}
        consecuencia={{ variante: "info", texto: msg("permisos.confirmar_quitar_ayuda") }}
        accion={{ texto: msg("permisos.quitar"), variante: "destructivo", icono: "trash-2" }}
        cancelar="#"
        accionFormulario="#"
      />
    ),
  },
};
