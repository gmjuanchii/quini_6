// [005] RN-04, T045: BarraResultados sin filtros, con 1 y con 7 (pasan de línea a 360 px), con acción.
import type { Meta, StoryObj } from "@storybook/nextjs-vite";

import { BarraResultados } from "./barra-resultados";
import { boton } from "./ui/variantes";

const siete = [
  "Año: 2026",
  "Número desde: 3300",
  "Número hasta: 3400",
  "Fecha desde: 01/03/2026",
  "Fecha hasta: 30/11/2026",
  "Estado: Incompleto",
  "Revisión: Listo para publicar",
].map((texto, i) => ({ texto, quitar: `?f=${i}` }));

const accion = (
  <button type="submit" data-variante="secundario" className={boton({ variante: "secundario" })}>
    Publicar los 12 sorteos filtrados
  </button>
);

const meta = {
  title: "Componentes/BarraResultados",
  component: BarraResultados,
  args: { rango: "Sorteos 1 a 12 de 12" },
} satisfies Meta<typeof BarraResultados>;
export default meta;
type Historia = StoryObj<typeof meta>;

export const SinFiltros: Historia = {};
export const UnFiltroConAccion: Historia = {
  args: { aplicados: siete.slice(0, 1), quitarTodos: "#", children: accion },
};
export const SieteFiltrosA360: Historia = {
  args: { aplicados: siete, quitarTodos: "#", children: accion },
  decorators: [
    (Historia) => (
      <div style={{ maxWidth: 360 }}>
        <Historia />
      </div>
    ),
  ],
};
