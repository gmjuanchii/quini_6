// [004] contracts/componentes.md § 4.1: ResumenLote (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { ResumenLote, type PublicacionLote } from "./resumen-lote";

const LOTE = {
  id: 1,
  estado: "PREPARADA",
  estado_texto: "Por confirmar",
  conteos: {
    sorteos: 102,
    bloques: 816,
    correcciones: 4,
    con_advertencias: 16,
    fuera: 6,
    por_modalidad: [
      { modalidad: "PRIMER_SORTEO", modalidad_texto: "Primer Sorteo", numeros: 102, premios: 101 },
      { modalidad: "LA_SEGUNDA", modalidad_texto: "La Segunda", numeros: 102, premios: 102 },
    ],
  },
  fuera: {
    elementos: [
      {
        numero: 3213,
        bloques: [
          {
            modalidad_texto: "Primer Sorteo",
            bloque_texto: "Números",
            motivos: ["Observado: Observación de prueba"],
          },
        ],
      },
    ],
    pagina: 1,
    paginas: 1,
    total: 1,
    tiene_anterior: false,
    tiene_siguiente: false,
  },
  advertencias: [
    {
      numero: 3216,
      modalidad_texto: "La Segunda",
      bloque_texto: "Números",
      textos: ["Los seis números son iguales a los de Primer Sorteo en este sorteo."],
    },
  ],
  publicados: [],
} as unknown as PublicacionLote;

const meta = {
  title: "Componentes/ResumenLote",
  component: ResumenLote,
  args: { lote: LOTE },
} satisfies Meta<typeof ResumenLote>;
export default meta;
export const Confirmacion: StoryObj<typeof meta> = {};
