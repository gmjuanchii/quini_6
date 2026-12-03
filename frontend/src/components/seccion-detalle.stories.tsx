// [005] RN-07, T049: SeccionDetalle de nivel 2 y 3, con y sin acciones.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { SeccionDetalle } from "./seccion-detalle";
import { boton } from "./ui/variantes";

const meta = {
  title: "Componentes/SeccionDetalle",
  component: SeccionDetalle,
  args: { id: "fuentes", titulo: "Fuentes", children: <p>Contenido de la sección.</p> },
} satisfies Meta<typeof SeccionDetalle>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Nivel2: Historia = {};
export const Nivel3: Historia = { args: { nivel: 3 } };
export const ConAcciones: Historia = {
  args: {
    acciones: (
      <a href="#" data-variante="secundario" className={boton({ variante: "secundario" })}>
        Descargar CSV
      </a>
    ),
  },
};
