// [005] RN-01, RN-02, T075: pie de formulario ("Cancelar" secundario y la acción), a 1280 y a 360 px.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { AccionesFormulario } from "./acciones-formulario";
import { boton } from "./ui/variantes";

const accion = (
  <button type="submit" data-variante="principal" className={boton({ variante: "principal" })}>
    {msg("rot.adm_guardar_borrador")}
  </button>
);

const meta = {
  title: "Componentes/AccionesFormulario",
  component: AccionesFormulario,
  args: { cancelar: "#cancelar", children: accion },
} satisfies Meta<typeof AccionesFormulario>;

export default meta;
type Historia = StoryObj<typeof meta>;

export const ConCancelar: Historia = {};
export const SoloLaAccion: Historia = { args: { cancelar: undefined } };
export const A360: Historia = {
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
