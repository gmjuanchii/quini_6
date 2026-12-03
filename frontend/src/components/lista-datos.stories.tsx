// [005] RN-08, T047: ListaDatos apilada, en línea y con un valor largo escrito por una persona.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { ListaDatos } from "./lista-datos";

const datos = [
  { rotulo: "Fecha", valor: "28/11/2026" },
  { rotulo: "Completitud", valor: "Completo" },
  { rotulo: "Jugadas", valor: "12" },
];

const meta = {
  title: "Componentes/ListaDatos",
  component: ListaDatos,
  args: { datos },
} satisfies Meta<typeof ListaDatos>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Apilada: Historia = {};
export const EnLinea: Historia = { args: { enLinea: true } };
export const ValorLargoA360: Historia = {
  args: {
    datos: [
      ...datos,
      {
        rotulo: "Ejecutada por",
        valor: "una.cuenta.con.un.correo.muy.largo@dominio-largo.example",
        usuario: true,
      },
    ],
  },
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
