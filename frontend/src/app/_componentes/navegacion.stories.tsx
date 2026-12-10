// [005] T059, UX-SIS-02: NavBar, AccountMenu y ThemeSelect en la galería (faltaban), en ambos temas.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { AccountMenu } from "./account-menu";
import { NavBar } from "./nav-bar";
import { ThemeSelect } from "./theme-select";

const meta = {
  title: "Estructura/NavBar",
  component: NavBar,
  args: {
    sesion: { correo: null, es_administrador: false, vence_en: null },
    ruta: "/resultados/",
    tema: "dispositivo",
  },
} satisfies Meta<typeof NavBar>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const Visitante: Historia = {};
export const Usuaria: Historia = {
  args: {
    sesion: { correo: "usuaria@e2e.local", es_administrador: false, vence_en: null },
    ruta: "/mis-jugadas/",
  },
};
export const Administracion: Historia = {
  args: {
    sesion: { correo: "admin@e2e.local", es_administrador: true, vence_en: null },
    ruta: "/administracion/",
  },
};
export const MenuDeCuenta: Historia = {
  render: () => <AccountMenu correo="una.cuenta.con.un.correo.largo@e2e.local" />,
};
export const SelectorDeTema: Historia = {
  render: () => <ThemeSelect actual="dispositivo" ruta="/resultados/" />,
};
