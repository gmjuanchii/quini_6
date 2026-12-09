/**
 * EvolucionChart (rediseño de Estadísticas, 08/12/2026): evolución del monto destinado, un gráfico
 * de líneas en SVG generado en el servidor (componente de servidor, sin bibliotecas ni JavaScript de
 * cliente). Mismo cálculo que `estadisticas/graficos.py :: calcular_evolucion` y mismo marcado que
 * `templates/estadisticas/_evolucion.html`: dos tamaños (ancho desde 768 px, angosto por debajo),
 * "Mostrar" con enlaces (la modalidad consultada o todas) y la lista de modalidades con de cuánto a
 * cuánto fue cada una y si subió o bajó, en texto. Colores: tintas de modalidad de ui/papel.css.
 */
import type { components } from "@/api/esquema";
import { fecha, millones as enMillones, porcentaje } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

export type SerieDestinado = components["schemas"]["SerieDestinadoEst"];

export const TAMANIOS = {
  ancho: { ancho: 720, alto: 260, texto: 12, marcasX: 6 },
  angosto: { ancho: 360, alto: 240, texto: 14, marcasX: 3 },
} as const;
export const MAXIMO_PUNTOS_VISIBLES = 40;
const MULTIPLOS = [1, 2, 2.5, 5, 10];

/** `$ 354,7 M` (texto del catálogo). */
export function millones(valor: string, decimales = 1): string {
  return msg("rot.est_millones", { monto: enMillones(valor, decimales) });
}

/** El menor paso 1, 2, 2,5 o 5 × 10ⁿ con el que `divisiones` pasos cubren el máximo. */
export function pasoRedondo(maximo: number, divisiones = 4): number {
  if (maximo <= 0) return 1_000_000;
  const crudo = maximo / divisiones;
  const potencia = 10 ** Math.floor(Math.log10(crudo));
  return (MULTIPLOS.find((m) => m * potencia >= crudo) ?? 10) * potencia;
}

/**
 * Índices de los picos: un sorteo que supera al anterior y no es superado por el siguiente (el pozo
 * acumulado justo antes de que alguien lo gane). Como `picos` de `estadisticas/graficos.py`.
 */
export function picos(serie: SerieDestinado): number[] {
  const v = serie.puntos.map((p) => Number(p.destinado));
  return v.flatMap((actual, i) =>
    i > 0 && i < v.length - 1 && (v[i - 1] ?? 0) < actual && actual >= (v[i + 1] ?? 0) ? [i] : [],
  );
}

/** Python `round(x, 1)`. */
function r1(valor: number): number {
  return Math.round(valor * 10) / 10;
}

/** Python `round(x)` (la mitad va al par), para elegir las mismas fechas rotuladas que Django. */
function redondearPar(valor: number): number {
  const piso = Math.floor(valor);
  if (Math.abs(valor - piso - 0.5) < 1e-9) return piso % 2 === 0 ? piso : piso + 1;
  return Math.round(valor);
}

/** `AAAA-MM-DD` → [año, mes, día]. */
function partes(iso: string): [number, number, number] {
  const [a = 0, m = 1, d = 1] = iso.split("-").map(Number);
  return [a, m, d];
}

function dia(iso: string): number {
  const [a, m, d] = partes(iso);
  return Date.UTC(a, m - 1, d) / 86_400_000;
}

/** Fechas rotuladas: con menos de 62 días, sorteos repartidos; si no, comienzos de mes. */
function marcasX(fechas: string[], cantidad: number): string[] {
  const primera = fechas[0] ?? "";
  const ultima = fechas.at(-1) ?? "";
  if (dia(ultima) - dia(primera) <= 62) {
    if (fechas.length <= cantidad) return fechas;
    const ultimo = fechas.length - 1;
    const indices = [
      ...new Set(
        Array.from({ length: cantidad }, (_, i) => redondearPar((i * ultimo) / (cantidad - 1))),
      ),
    ].sort((a, b) => a - b);
    return indices.map((i) => fechas[i] ?? "");
  }
  const meses: string[] = [];
  let [anio, mes] = partes(primera);
  for (;;) {
    mes += 1;
    if (mes > 12) {
      anio += 1;
      mes = 1;
    }
    const inicio = `${anio}-${String(mes).padStart(2, "0")}-01`;
    if (inicio > ultima) break;
    meses.push(inicio);
  }
  const salto = Math.ceil(meses.length / cantidad);
  return meses.filter((_, i) => i % salto === 0);
}

function textoFecha(iso: string, porMes: boolean): string {
  const [a, m, d] = iso.split("-");
  return porMes ? `${m}/${a}` : `${d}/${m}`;
}

export function calcularEvolucion(
  series: SerieDestinado[],
  consultada: string,
  tamanio: keyof typeof TAMANIOS,
) {
  const t = TAMANIOS[tamanio];
  const { ancho, alto, texto } = t;
  const arriba = texto + 8;
  const base = alto - texto - 12;
  const izquierda = 4;
  const derecha = ancho - 4;

  const fechas = [...new Set(series.flatMap((s) => s.puntos.map((p) => p.fecha)))].sort();
  const maximo = Math.max(0, ...series.flatMap((s) => s.puntos.map((p) => Number(p.destinado))));
  const paso = pasoRedondo(maximo);
  const divisiones = maximo ? Math.max(1, Math.ceil(maximo / paso)) : 4;
  const tope = paso * divisiones;
  const enMillonesPaso = paso / 1_000_000;
  const decimales =
    [0, 1, 2].find(
      (d) => Math.abs(Math.round(enMillonesPaso * 10 ** d) - enMillonesPaso * 10 ** d) < 1e-9,
    ) ?? 6;

  const primera = fechas[0] ?? "";
  const dias = dia(fechas.at(-1) ?? primera) - dia(primera);
  const x = (f: string) =>
    dias === 0
      ? r1((izquierda + derecha) / 2)
      : r1(izquierda + ((derecha - izquierda) * (dia(f) - dia(primera))) / dias);
  const y = (valor: number) => r1(base - ((base - arriba) * valor) / tope);

  const cuadricula = Array.from({ length: divisiones + 1 }, (_, i) => ({
    y: y(paso * i),
    yTexto: r1(y(paso * i) - 5),
    // La línea del cero no lleva rótulo: el pie aclara que el eje empieza en cero.
    texto: i ? millones((paso * i).toFixed(2), decimales) : "",
  }));
  const porMes = dias > 62;
  const marcas = marcasX(fechas, t.marcasX).map((f) => {
    const posicion = x(f);
    const anclaje: "start" | "end" | "middle" =
      posicion < 30 ? "start" : posicion > ancho - 30 ? "end" : "middle";
    return { x: posicion, texto: textoFecha(f, porMes), anclaje };
  });

  const sola = series.length === 1;
  const trazos = series.map((s) => {
    const coordenadas = s.puntos.map((p) => [x(p.fecha), y(Number(p.destinado))] as const);
    const puntos = coordenadas.map(([a, b]) => `${a},${b}`).join(" ");
    const xInicial = coordenadas[0]?.[0];
    const xFinal = coordenadas.at(-1)?.[0];
    const linea = coordenadas.map(([a, b]) => `${a},${b}`).join(" L");
    const area =
      sola && coordenadas.length > 1 ? `M${xInicial},${base} L${linea} L${xFinal},${base} Z` : null;
    const visibles = coordenadas.length <= MAXIMO_PUNTOS_VISIBLES;
    const enPico = new Set(picos(s));
    const circulos = s.puntos
      .map((p, i) => ({
        clave: p.sorteo,
        x: coordenadas[i]?.[0] ?? 0,
        y: coordenadas[i]?.[1] ?? 0,
        titulo: msg("rot.est_evolucion_punto", {
          modalidad: s.modalidad_nombre,
          sorteo: p.sorteo,
          fecha: fecha(p.fecha),
          monto: millones(p.destinado),
        }),
        visible: visibles || enPico.has(i) || i === s.puntos.length - 1,
      }))
      .filter((c) => c.visible);
    return {
      slug: s.slug,
      consultada: s.modalidad === consultada,
      puntos,
      area,
      circulos,
    };
  });
  // La consultada se dibuja última, encima de las demás.
  trazos.sort((a, b) => Number(a.consultada) - Number(b.consultada));
  return {
    // El pie del gráfico avisa cuando los puntos marcan solo los picos.
    soloPicos: series.some((s) => s.puntos.length > MAXIMO_PUNTOS_VISIBLES),
    ancho,
    alto,
    texto,
    izquierda,
    derecha,
    cuadricula,
    marcasX: marcas,
    yMarcasX: alto - 4,
    series: trazos,
  };
}

/** "Subió 215,90 %", "Bajó 12,00 %" o "Sin cambios" (como `_tendencia` de Django). */
export function textoTendencia(s: SerieDestinado): string {
  if (s.tendencia === "igual") return msg("est.tendencia_igual");
  if (s.variacion === null || s.variacion === undefined) return msg("est.tendencia_sube_sin_base");
  return msg(s.tendencia === "sube" ? "est.tendencia_sube" : "est.tendencia_baja", {
    porcentaje: porcentaje(s.variacion.replace(/^-/, "")),
  });
}

function Svg({
  g,
  sufijo,
  className,
  titulo,
  descripcion,
}: {
  g: ReturnType<typeof calcularEvolucion>;
  sufijo: string;
  className: string;
  titulo: string;
  descripcion: string;
}) {
  return (
    <svg
      viewBox={`0 0 ${g.ancho} ${g.alto}`}
      role="img"
      aria-labelledby={`evolucion-titulo-${sufijo} evolucion-desc-${sufijo}`}
      className={`${className} h-auto w-full`}
      preserveAspectRatio="xMidYMid meet"
      data-tamanio={sufijo}
    >
      <title id={`evolucion-titulo-${sufijo}`}>{titulo}</title>
      <desc id={`evolucion-desc-${sufijo}`}>{descripcion}</desc>
      <g className="guias">
        {g.cuadricula.map((c, i) => (
          <g key={c.y}>
            <line
              className={i === 0 ? "guia guia--cero" : "guia"}
              x1={g.izquierda}
              x2={g.derecha}
              y1={c.y}
              y2={c.y}
            />
            {c.texto && (
              <text x={g.izquierda} y={c.yTexto} fontSize={g.texto}>
                {c.texto}
              </text>
            )}
          </g>
        ))}
        {g.marcasX.map((m) => (
          <text key={m.x} x={m.x} y={g.yMarcasX} textAnchor={m.anclaje} fontSize={g.texto}>
            {m.texto}
          </text>
        ))}
      </g>
      {g.series.map((s) => (
        <g
          key={s.slug}
          className={`serie serie--${s.slug}${s.consultada ? "serie--consultada" : ""}`}
        >
          {s.area && <path className="area" d={s.area} />}
          <polyline className="trazo" points={s.puntos} />
          {s.circulos.map((c) => (
            <circle key={c.clave} cx={c.x} cy={c.y} r="3">
              <title>{c.titulo}</title>
            </circle>
          ))}
        </g>
      ))}
    </svg>
  );
}

export function EvolucionChart({
  series,
  modalidad,
  modalidadNombre,
  todas,
  hrefModalidad,
  hrefTodas,
  desde,
  hasta,
}: {
  /** Las series que se muestran: la de la modalidad consultada o todas. */
  series: SerieDestinado[];
  modalidad: string;
  modalidadNombre: string;
  todas: boolean;
  hrefModalidad: string;
  hrefTodas: string;
  desde: string;
  hasta: string;
}) {
  const titulo = msg("rot.est_evolucion_grafico", {
    modalidades: series.map((s) => s.modalidad_nombre).join(", "),
  });
  const descripcion = msg("rot.est_evolucion_desc", { desde: fecha(desde), hasta: fecha(hasta) });
  const ancho = calcularEvolucion(series, modalidad, "ancho");
  const angosto = calcularEvolucion(series, modalidad, "angosto");
  return (
    <section className="est-hoja est-evolucion" aria-labelledby="titulo-evolucion">
      <div className="est-evolucion__cabeza">
        <h2 id="titulo-evolucion" className="est-modalidad">
          {msg("est.evolucion_titulo")}
        </h2>
        <div className="est-alternar" role="group" aria-labelledby="est-alternar-rotulo">
          <span id="est-alternar-rotulo" className="est-alternar__rotulo">
            {msg("est.evolucion_mostrar")}
          </span>
          <a href={`${hrefModalidad}#titulo-evolucion`} aria-current={todas ? undefined : "true"}>
            {modalidadNombre}
          </a>
          <a href={`${hrefTodas}#titulo-evolucion`} aria-current={todas ? "true" : undefined}>
            {msg("est.evolucion_todas")}
          </a>
        </div>
      </div>
      <figure className={todas ? "est-lineas est-lineas--todas" : "est-lineas"}>
        <Svg
          g={ancho}
          sufijo="ancho"
          className="hidden md:block"
          titulo={titulo}
          descripcion={descripcion}
        />
        <Svg
          g={angosto}
          sufijo="angosto"
          className="block md:hidden"
          titulo={titulo}
          descripcion={descripcion}
        />
        <figcaption>
          {msg(ancho.soloPicos ? "est.evolucion_pie_picos" : "est.evolucion_pie")}
        </figcaption>
      </figure>
      <ul className="est-series" aria-label={msg("est.evolucion_resumen")}>
        {series.map((s) => (
          <li
            key={s.slug}
            className={`serie--${s.slug}`}
            aria-current={todas && s.modalidad === modalidad ? "true" : undefined}
          >
            <span className="est-series__trazo" aria-hidden="true" />
            <span className="est-series__nombre">{s.modalidad_nombre}</span>
            <span className="est-series__rango">
              {msg("est.evolucion_rango", { inicio: millones(s.inicio), fin: millones(s.fin) })}
            </span>
            <span className={`est-tendencia est-tendencia--${s.tendencia}`}>
              {textoTendencia(s)}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
