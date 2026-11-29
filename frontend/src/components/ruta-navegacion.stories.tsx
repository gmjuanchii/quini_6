// [004] contracts/componentes.md § 1: RutaNavegacion con uno y varios niveles (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { RutaNavegacion } from "./ruta-navegacion";

const meta = {
  title: "Componentes/RutaNavegacion",
  component: RutaNavegacion,
  args: {
    niveles: [
      { texto: msg("adm.titulo"), href: "#" },
      { texto: msg("adm.opcion_sorteos"), href: "#" },
      { texto: msg("carga.titulo"), href: "#" },
      { texto: msg("carga.titulo_carga", { fecha_hora: "01/10/2026 10:30" }) },
    ],
  },
} satisfies Meta<typeof RutaNavegacion>;
export default meta;
export const VariosNiveles: StoryObj<typeof meta> = {};
export const UnNivel: StoryObj<typeof meta> = { args: { niveles: [{ texto: msg("adm.titulo") }] } };
