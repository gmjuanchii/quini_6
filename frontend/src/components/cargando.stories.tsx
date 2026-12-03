// [005] AC-2.8, T050: marcador de carga (con "reducir movimiento" el icono no gira: motion-safe).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { Cargando } from "./cargando";
import { IndicadorNavegacion } from "./indicador-navegacion";

const meta = {
  title: "Componentes/Cargando",
  component: Cargando,
} satisfies Meta<typeof Cargando>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Reposo: Historia = {};

/** IndicadorNavegacion inactivo: no dibuja nada hasta que empieza una navegación del cliente. */
export const IndicadorInactivo: Historia = {
  render: () => <IndicadorNavegacion marcador={<Cargando />} />,
};
