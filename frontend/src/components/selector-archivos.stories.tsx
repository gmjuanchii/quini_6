// [004] contracts/componentes.md § 1: SelectorArchivos en reposo y con error (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { SelectorArchivos } from "./selector-archivos";

const meta = {
  title: "Componentes/SelectorArchivos",
  component: SelectorArchivos,
  args: { limites: { archivos: 20, bytes_archivo: 5242880, bytes_lote: 52428800 } },
} satisfies Meta<typeof SelectorArchivos>;
export default meta;
export const Reposo: StoryObj<typeof meta> = {};
export const ConError: StoryObj<typeof meta> = { args: { error: msg("carga.lote_excedido") } };
