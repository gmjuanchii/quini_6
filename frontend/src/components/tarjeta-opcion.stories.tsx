// [004] contracts/componentes.md § 1: TarjetaOpcion (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { TarjetaOpcion } from "./tarjeta-opcion";

const meta = {
  title: "Componentes/TarjetaOpcion",
  component: TarjetaOpcion,
  args: {
    opcion: {
      clave: "permisos",
      titulo: msg("adm.opcion_permisos"),
      descripcion: msg("adm.opcion_permisos_ayuda"),
      href: "#",
    },
  },
} satisfies Meta<typeof TarjetaOpcion>;
export default meta;
export const Reposo: StoryObj<typeof meta> = {};
