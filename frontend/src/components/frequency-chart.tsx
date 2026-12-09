/**
 * FrequencyChart ([001] R-11; [003] AC-7.5, FR-024, R-18, CHK022): gráfico de barras en SVG
 * generado en el servidor (componente de servidor, sin Recharts ni JavaScript de cliente), con el
 * mismo cálculo que `estadisticas/views.py :: _grafico` y el mismo marcado que
 * `templates/estadisticas/_grafico.html`: `role="img"` con título y descripción y los colores de
 * `ui/papel.css` en ambos temas. [005] AC-7.5, R-15, T126: la misma información en dos orientaciones
 * (verticales desde 768 px, horizontales por debajo, con un viewBox de 360 de ancho y rótulos de 14),
 * calculadas por la misma función.
 *
 * Rediseño (prototipo/interface-design, 08/12/2026): cada barra en su casillero, los 46 números
 * rotulados y el consultado con el resaltador en su casillero y en su rótulo (ui/estadisticas.css).
 */
import { dosDigitos } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";

export const ANCHO_BARRA = 10;
export const ALTO_GRAFICO = 150;
export const MARGEN_INFERIOR = 16;
export const ANCHO_HORIZONTAL = 360;
export const ALTO_FILA = 18;
export const INICIO_BARRA = 34;
export const LARGO_MAXIMO = 286;
const ALTO_BARRA_HORIZONTAL = 10;

export type Frecuencia = { numero: number; frecuencia: number };

export type Barra = {
  numero: number;
  frecuencia: number;
  x: number;
  xTexto: number;
  xMarca: number;
  y: number;
  alto: number;
  ancho: number;
  consultado: boolean;
};

/** Python `round(x, 2)` para los valores de este gráfico (siempre positivos). */
function redondear2(valor: number): number {
  return Math.round((valor + Number.EPSILON) * 100) / 100;
}

function redondear1(valor: number): number {
  return Math.round((valor + Number.EPSILON) * 10) / 10;
}

/** El mismo cálculo que `_grafico` de Django: alto proporcional al máximo. */
export function calcularGrafico(numeros: Frecuencia[], consultado: number | null) {
  const maximo = Math.max(0, ...numeros.map((f) => f.frecuencia)) || 1;
  const barras: Barra[] = numeros.map((f) => {
    const alto = redondear2((ALTO_GRAFICO * f.frecuencia) / maximo);
    return {
      numero: f.numero,
      frecuencia: f.frecuencia,
      x: f.numero * ANCHO_BARRA + 1,
      xTexto: f.numero * ANCHO_BARRA + ANCHO_BARRA / 2,
      xMarca: f.numero * ANCHO_BARRA,
      y: redondear2(ALTO_GRAFICO - alto),
      alto,
      ancho: ANCHO_BARRA - 2,
      consultado: f.numero === consultado,
    };
  });
  const filas = numeros.map((f, i) => ({
    numero: f.numero,
    frecuencia: f.frecuencia,
    y: i * ALTO_FILA + 4,
    yTexto: i * ALTO_FILA + 14,
    yMarca: i * ALTO_FILA + 0.5,
    largo: redondear1((LARGO_MAXIMO * f.frecuencia) / maximo),
    consultado: f.numero === consultado,
  }));
  return {
    barras,
    ancho: barras.length * ANCHO_BARRA,
    alto: ALTO_GRAFICO + MARGEN_INFERIOR,
    base: ALTO_GRAFICO,
    yTexto: ALTO_GRAFICO + 12,
    // El resaltador cubre la columna entera del consultado, del borde superior a su rótulo.
    yMarca: -4,
    altoMarca: ALTO_GRAFICO + MARGEN_INFERIOR + 3,
    filas,
    altoHorizontal: filas.length * ALTO_FILA + 2,
  };
}

export function FrequencyChart({
  numeros,
  consultado,
  modalidad,
  cantidadSorteos,
  hrefNumero,
}: {
  numeros: Frecuencia[];
  consultado: number | null;
  modalidad: string;
  cantidadSorteos: number;
  /** 09/12/2026: cada barra es un enlace que consulta su número y vuelve a `#frecuencias`. */
  hrefNumero: (numero: number) => string;
}) {
  const g = calcularGrafico(numeros, consultado);
  const descripcion =
    msg(cantidadSorteos === 1 ? "rot.est_grafico_desc_uno" : "rot.est_grafico_desc", {
      n: cantidadSorteos,
    }) +
    (consultado !== null
      ? msg("rot.est_grafico_resaltado", { numero: dosDigitos(consultado) })
      : "") +
    ".";
  const titulo = msg("rot.est_grafico_titulo", { modalidad });
  const barra = (numero: number, frecuencia: number) =>
    msgCantidad("rot.est_barra_consultar", frecuencia, { numero: dosDigitos(numero), frecuencia });
  return (
    <figure className="est-grafico" data-grafico="">
      <svg
        viewBox={`0 0 ${g.ancho} ${g.alto}`}
        role="img"
        aria-labelledby="grafico-titulo grafico-descripcion"
        className="hidden h-auto w-full md:block"
        preserveAspectRatio="xMidYMid meet"
        data-orientacion="vertical"
      >
        <title id="grafico-titulo">{titulo}</title>
        <desc id="grafico-descripcion">{descripcion}</desc>
        {g.barras.map((b) => (
          <a key={b.numero} href={hrefNumero(b.numero)} className="barra-enlace">
            <title>{barra(b.numero, b.frecuencia)}</title>
            {b.consultado && (
              <rect
                className="marca"
                x={b.xMarca}
                y={g.yMarca}
                width={ANCHO_BARRA}
                height={g.altoMarca}
                rx="2"
              />
            )}
            <rect
              className={b.consultado ? "casillero casillero--consultado" : "casillero"}
              x={b.x}
              y="0"
              width={b.ancho}
              height={g.base}
              rx="2"
            />
            <rect
              className={b.consultado ? "barra barra--consultada" : "barra"}
              x={b.x}
              y={b.y}
              width={b.ancho}
              height={b.alto}
              rx="2"
            />
            <text
              x={b.xTexto}
              y={g.yTexto}
              textAnchor="middle"
              fontSize="8.5"
              className={b.consultado ? "rotulo rotulo--consultado" : "rotulo"}
            >
              {dosDigitos(b.numero)}
            </text>
          </a>
        ))}
      </svg>
      <svg
        viewBox={`0 0 ${ANCHO_HORIZONTAL} ${g.altoHorizontal}`}
        role="img"
        aria-labelledby="grafico-titulo-h grafico-descripcion-h"
        className="block h-auto w-full md:hidden"
        preserveAspectRatio="xMidYMin meet"
        data-orientacion="horizontal"
      >
        <title id="grafico-titulo-h">{titulo}</title>
        <desc id="grafico-descripcion-h">{descripcion}</desc>
        {g.filas.map((f) => (
          <a key={f.numero} href={hrefNumero(f.numero)} className="barra-enlace">
            <title>{barra(f.numero, f.frecuencia)}</title>
            {f.consultado && (
              <rect className="marca" x="0" y={f.yMarca} width="360" height="17" rx="3" />
            )}
            <text
              x="17"
              y={f.yTexto}
              textAnchor="middle"
              fontSize="14"
              className={f.consultado ? "rotulo rotulo--consultado" : "rotulo"}
            >
              {dosDigitos(f.numero)}
            </text>
            <rect
              className={f.consultado ? "casillero casillero--consultado" : "casillero"}
              x={INICIO_BARRA}
              y={f.y}
              width={LARGO_MAXIMO}
              height={ALTO_BARRA_HORIZONTAL}
              rx="2"
            />
            <rect
              className={f.consultado ? "barra barra--consultada" : "barra"}
              x={INICIO_BARRA}
              y={f.y}
              width={f.largo}
              height={ALTO_BARRA_HORIZONTAL}
              rx="2"
            />
            <text
              x="352"
              y={f.yTexto}
              textAnchor="end"
              fontSize="14"
              className={f.consultado ? "valor rotulo--consultado" : "valor"}
            >
              {f.frecuencia}
            </text>
          </a>
        ))}
      </svg>
      <figcaption>{msg("rot.est_grafico_pie")}</figcaption>
    </figure>
  );
}
