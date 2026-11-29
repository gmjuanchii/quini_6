// [004] contracts/componentes.md § 4.1: FiltrosSorteos (Storybook).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { FiltrosSorteos } from "./filtros-sorteos";

const meta = {
  title: "Componentes/FiltrosSorteos",
  component: FiltrosSorteos,
  args: {
    datos: {
      accion: "#",
      valores: {},
      errores: {},
      aplicados: 0,
      resumen: "",
      anios: [2024, 2023],
      estados: [
        { valor: "sin_resultados", texto: "Resultados pendientes" },
        { valor: "incompleto", texto: "Incompleto" },
        { valor: "completo", texto: "Completo" },
      ],
      revisiones: [
        { valor: "con_errores", texto: msg("revision.con_errores") },
        { valor: "listo", texto: msg("revision.listo") },
      ],
    },
  },
} satisfies Meta<typeof FiltrosSorteos>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Plegado: Historia = {};

export const ConFiltros: Historia = {
  args: {
    datos: {
      ...meta.args.datos,
      valores: { anio: "2024", revision: "con_errores" },
      aplicados: 2,
      resumen: "Filtros: año 2024 · revisión: con errores bloqueantes",
    },
  },
};

export const ConErrores: Historia = {
  args: {
    datos: {
      ...meta.args.datos,
      valores: { numero_desde: "3300", numero_hasta: "3200" },
      errores: { numero_desde: msg("listado.numero_rango") },
    },
  },
};
