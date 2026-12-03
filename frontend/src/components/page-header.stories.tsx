// [005] RN-08, T044: PageHeader con y sin ruta, con y sin insignia, 0 a 3 acciones y título largo.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { msg } from "@/lib/mensajes";

import { PageHeader } from "./page-header";
import { Insignia } from "./status-badge";
import { boton } from "./ui/variantes";

const niveles = [
  { texto: msg("adm.titulo"), href: "/administracion/" },
  { texto: msg("adm.opcion_sorteos"), href: "/administracion/concursos/" },
  { texto: "Sorteo N.º 3319" },
];

const acciones = ["Modificar sorteo", "Ver historial", "Ver página pública"].map((texto) => (
  <a key={texto} href="#" data-variante="secundario" className={boton({ variante: "secundario" })}>
    {texto}
  </a>
));

const meta = {
  title: "Componentes/PageHeader",
  component: PageHeader,
  args: { niveles },
} satisfies Meta<typeof PageHeader>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const ConRuta: Historia = {};
export const SinRuta: Historia = {
  args: {
    conRuta: false,
    niveles: [{ texto: msg("nav.resultados"), href: "/resultados/" }, { texto: "Sorteo N.º 3319" }],
  },
};
export const ConInsigniaYDatos: Historia = {
  args: {
    insignia: <Insignia texto="Listo para publicar" variante="success" icono="circle-check" />,
    datos: [
      { rotulo: "Fecha", valor: "28/11/2026" },
      { rotulo: "Jugadas", valor: "12" },
    ],
  },
};
export const TresAcciones: Historia = { args: { acciones } };
export const TituloLargoA360: Historia = {
  args: {
    niveles: [...niveles.slice(0, 2), { texto: "Sorteo N.º 3320 — sorteo del 02/12/2026" }],
    acciones: acciones.slice(0, 1),
  },
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
