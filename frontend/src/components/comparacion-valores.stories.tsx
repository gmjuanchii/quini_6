// [004] contracts/componentes.md § 1: ComparacionValores con una fila que cambia.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { ComparacionValores } from "./comparacion-valores";

const meta = {
  title: "Componentes/ComparacionValores",
  component: ComparacionValores,
  args: {
    filas: [
      {
        clave: "UNICO.ganadores",
        rotulo: "Premio Revancha: Ganadores",
        publicado: "1",
        nuevo: "1",
        cambia: false,
      },
      {
        clave: "UNICO.importe_categoria",
        rotulo: "Premio Revancha: Importe destinado a la categoría",
        publicado: "$ 1.450.000.000,00",
        nuevo: "$ 1.500.000.000,00",
        cambia: true,
      },
    ],
  },
} satisfies Meta<typeof ComparacionValores>;
export default meta;
export const ConCambios: StoryObj<typeof meta> = {};
