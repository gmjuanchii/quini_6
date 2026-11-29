// [004] contracts/componentes.md § 4.1: InsigniaRevision, las cinco situaciones de RN-22 (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { InsigniaRevision } from "./insignia-revision";

const meta = {
  title: "Componentes/InsigniaRevision",
  component: InsigniaRevision,
  args: {
    revision: {
      situacion: "CON_ERRORES",
      texto: "Con errores bloqueantes: 2 bloques",
      bloques: 2,
      clase: "revision-error",
      icono: "circle-x",
    },
  },
} satisfies Meta<typeof InsigniaRevision>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const ConErrores: Historia = {};
export const PublicacionIndividual: Historia = {
  args: {
    revision: {
      situacion: "PUBLICACION_INDIVIDUAL",
      texto: "Requiere publicación individual: 1 bloque",
      bloques: 1,
      clase: "revision-individual",
      icono: "triangle-alert",
    },
  },
};
export const ConAdvertencias: Historia = {
  args: {
    revision: {
      situacion: "CON_ADVERTENCIAS",
      texto: "Con advertencias: 3 bloques",
      bloques: 3,
      clase: "revision-advertencia",
      icono: "info",
    },
  },
};
export const Listo: Historia = {
  args: {
    revision: {
      situacion: "LISTO",
      texto: "Listo para publicar: 8 bloques",
      bloques: 8,
      clase: "revision-listo",
      icono: "circle-check",
    },
  },
};
export const SinPendientes: Historia = {
  args: {
    revision: {
      situacion: "SIN_PENDIENTES",
      texto: "Sin pendientes",
      bloques: 0,
      clase: "revision-sin-pendientes",
      icono: "circle-dashed",
    },
  },
};
