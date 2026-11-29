// [004] contracts/componentes.md § 1: PanelOrigen cerrado (panel) y abierto (publicación).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { type OrigenBloque, PanelOrigen } from "./panel-origen";

const origen: OrigenBloque = {
  archivo: "estados-3.0.csv",
  carga: 4,
  descarga: "#",
  cargado_en: "2026-11-26T10:30:00-03:00",
  cargado_por: "admin1@ejemplo.com",
  version_contrato: "3.0",
  fuente_texto: "numerosganadores.com.ar (19/11/2026)",
  sorteo: {
    estado_texto: "Recuperado",
    motivos: [],
    combina_fuentes: false,
    sin_corroborar: false,
  },
  datos: [
    {
      clave: "UNICO.ganadores",
      rotulo: "Premio Revancha: Ganadores",
      procedencia: [
        "numerosganadores.com.ar https://numerosganadores.com.ar/sorteos/3424 2026-11-19 10:15:02",
      ],
      discrepancia: null,
      observaciones: [],
      marcas: [msg("carga.marca_sin_corroborar")],
    },
  ],
};

const meta = {
  title: "Componentes/PanelOrigen",
  component: PanelOrigen,
  args: { origen },
} satisfies Meta<typeof PanelOrigen>;
export default meta;
export const Cerrado: StoryObj<typeof meta> = {};
export const Abierto: StoryObj<typeof meta> = { args: { abierto: true } };
