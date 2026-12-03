// [005] RN-03, T054: Filtros plegado, desplegado, con error, con 0 y con 2 aplicados, a 360 y 1280 px.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { Filtros, type DatosFiltrosGenericos } from "./filtros";

const base: DatosFiltrosGenericos = {
  accion: "#",
  aplicados: 2,
  abierto: false,
  grupos: [
    {
      leyenda: msg("filtros.grupo_sorteo"),
      campos: [
        {
          nombre: "anio",
          etiqueta: msg("listado.anio"),
          tipo: "select",
          opciones: [{ valor: "2026", texto: "2026" }],
          valor: "2026",
        },
        { nombre: "numero_desde", etiqueta: msg("listado.numero_desde"), tipo: "numero" },
        { nombre: "numero_hasta", etiqueta: msg("listado.numero_hasta"), tipo: "numero" },
      ],
    },
    {
      leyenda: msg("filtros.grupo_fecha"),
      campos: [
        { nombre: "fecha_desde", etiqueta: msg("listado.fecha_desde"), tipo: "fecha" },
        { nombre: "fecha_hasta", etiqueta: msg("listado.fecha_hasta"), tipo: "fecha" },
      ],
    },
    {
      leyenda: msg("filtros.grupo_situacion"),
      campos: [
        { nombre: "estado", etiqueta: msg("listado.estado"), tipo: "select", opciones: [] },
        { nombre: "revision", etiqueta: msg("listado.revision"), tipo: "select", opciones: [] },
      ],
    },
  ],
};

const meta = {
  title: "Componentes/Filtros",
  component: Filtros,
  args: { datos: base },
} satisfies Meta<typeof Filtros>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const DosAplicados: Historia = {};
export const SinAplicados: Historia = { args: { datos: { ...base, aplicados: 0 } } };
export const Desplegado: Historia = { args: { datos: { ...base, abierto: true } } };
export const ConError: Historia = {
  args: {
    datos: {
      ...base,
      abierto: true,
      grupos: [
        {
          leyenda: msg("filtros.grupo_sorteo"),
          campos: [
            {
              nombre: "numero_desde",
              etiqueta: msg("listado.numero_desde"),
              tipo: "numero",
              valor: "abc",
              error: msg("listado.numero_invalido"),
            },
          ],
        },
      ],
    },
  },
};
export const PlegadoA360: Historia = {
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
