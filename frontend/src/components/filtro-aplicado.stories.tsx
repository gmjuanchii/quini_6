// [005] RN-04, T046: FiltroAplicado en reposo (el cursor y el foco se ven al interactuar).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { FiltroAplicado } from "./filtro-aplicado";

const meta = {
  title: "Componentes/FiltroAplicado",
  component: FiltroAplicado,
  args: { filtro: { texto: "Año: 2026", quitar: "#" } },
} satisfies Meta<typeof FiltroAplicado>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Reposo: Historia = {};
export const TextoLargo: Historia = {
  args: { filtro: { texto: "Revisión: Requiere publicación individual", quitar: "#" } },
};
