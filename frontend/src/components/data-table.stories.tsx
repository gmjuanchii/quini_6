// [003] contracts/componentes.md: DataTable con todos sus estados (Storybook, pedido § 7.3).
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { encabezados } from "@/lib/tablas";

import { DataTable } from "./data-table";

const columnas = [
  { id: "fecha", texto: msg("ext.col_fecha"), ordenable: true },
  { id: "ejecutada_por", texto: msg("rot.ejecutada_por") },
  { id: "periodo", texto: msg("rot.periodo"), ordenable: true },
];
const filas = Array.from({ length: 3 }, (_, i) => ({
  clave: String(i),
  enlace: true,
  celdas: {
    fecha: `2${i}/11/2026 12:15`,
    ejecutada_por: "admin@quini6.local",
    periodo: "01/11/2026 al 15/11/2026",
  },
}));

const meta = {
  title: "Componentes/DataTable",
  component: DataTable,
  args: { titulo: msg("ext.anteriores"), encabezados: encabezados({}, columnas, "-fecha"), filas },
} satisfies Meta<typeof DataTable>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const ConDatos: Historia = {};
export const OrdenAscendente: Historia = {
  args: { encabezados: encabezados({}, columnas, "periodo") },
};
export const Vacia: Historia = { args: { filas: [] } };

// [005] RN-06, T057: un ejemplo de cada tipo de columna, a 1280 y a 360 px.
const tipos = {
  titulo: "Tipos de columna",
  encabezados: [
    { id: "numero", texto: "Sorteo", tipo: "numero" as const },
    { id: "fecha", texto: "Fecha del sorteo", tipo: "fecha" as const },
    { id: "texto", texto: "Modalidad", tipo: "texto" as const },
    { id: "estado", texto: "Estado", tipo: "estado" as const },
    { id: "cifra", texto: "Importe individual", tipo: "cifra" as const },
  ],
  filas: [
    {
      clave: "1",
      celdas: {
        numero: "N.º 3319",
        fecha: "28/11/2026",
        texto: "Tradicional – Primer Sorteo",
        estado: "Publicado",
        cifra: "$ 1.500,50",
      },
    },
  ],
};
export const TiposDeColumna: Historia = { args: tipos };
export const TiposDeColumnaA360: Historia = {
  args: tipos,
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
