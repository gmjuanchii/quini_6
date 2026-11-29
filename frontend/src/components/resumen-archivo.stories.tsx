// [004] contracts/componentes.md § 1: ResumenArchivo en la revisión previa y al terminar.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { type ArchivoCarga, ResumenArchivo } from "./resumen-archivo";

const revision: ArchivoCarga = {
  orden: 1,
  nombre: "valido-3.0.csv",
  tamano: 29652,
  version_contrato: "3.0",
  filas: 27,
  sorteos: 3,
  crear: 3,
  reemplazar: 0,
  sin_cambios: 0,
  no_cargar: 0,
  legible: true,
  motivo_texto: null,
  insignia_texto: msg("carga.estado_en_revision"),
  insignia_variante: "neutral",
  errores: {
    elementos: [],
    pagina: 1,
    paginas: 1,
    total: 0,
    tiene_anterior: false,
    tiene_siguiente: false,
  },
  advertencias: [],
  sorteos_detalle: [
    {
      numero: 3420,
      resultado: "CREAR",
      resultado_texto: msg("carga.sorteo_crear"),
      motivo_texto: null,
    },
  ],
};

const meta = {
  title: "Componentes/ResumenArchivo",
  component: ResumenArchivo,
  args: { archivo: revision },
} satisfies Meta<typeof ResumenArchivo>;
export default meta;
export const RevisionPrevia: StoryObj<typeof meta> = {};
export const NoSePudoCargar: StoryObj<typeof meta> = {
  args: {
    archivo: {
      ...revision,
      nombre: "encabezado-roto.csv",
      legible: false,
      motivo_texto: msg("carga.motivo_encabezado"),
      insignia_texto: msg("carga.archivo_no_cargado"),
      insignia_variante: "danger",
      sorteos_detalle: [],
    },
  },
};
