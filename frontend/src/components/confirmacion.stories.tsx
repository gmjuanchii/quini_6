// [005] RN-09, T048: Confirmacion en reposo, con error en el campo y como confirmación no destructiva.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { Confirmacion } from "./confirmacion";

const meta = {
  title: "Componentes/Confirmacion",
  component: Confirmacion,
  args: {
    titulo: "¿Eliminar el sorteo N.º 3319?",
    datos: [
      { rotulo: "Fecha", valor: "28/11/2026" },
      { rotulo: "Jugadas", valor: msg("eliminar.jugadas_uno") },
    ],
    consecuencia: { variante: "danger", texto: msg("eliminar.irreversible") },
    accion: { texto: msg("eliminar.accion"), variante: "destructivo", icono: "trash-2" },
    cancelar: "#",
    accionFormulario: "#",
  },
} satisfies Meta<typeof Confirmacion>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Reposo: Historia = {};
export const ErrorEnElCampo: Historia = {
  args: {
    children: (
      <div className="campo campo--error">
        <label htmlFor="numero_confirmado">{msg("eliminar.escribir_numero")}</label>
        <input
          id="numero_confirmado"
          aria-invalid="true"
          aria-describedby="numero_confirmado_error"
        />
        <p className="error" id="numero_confirmado_error">
          {msg("eliminar.numero_no_coincide")}
        </p>
      </div>
    ),
  },
};
export const Publicar: Historia = {
  args: {
    titulo: "¿Publicar números de Revancha?",
    consecuencia: { variante: "info", texto: msg("rot.adm_correccion_explicacion") },
    accion: { texto: msg("rot.adm_publicar"), variante: "principal" },
  },
};
export const A360: Historia = {
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
