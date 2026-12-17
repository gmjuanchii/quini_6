/**
 * Piezas de las pantallas de Resultados ([001] US1; [003] FR-041, pantalla 4): el mismo marcado que
 * `templates/resultados/_bolillas.html`, `_listado.html`, `_busqueda_form.html` y `_modalidad.html`.
 * Componentes de servidor: la pantalla pública no necesita JavaScript propio (R-24).
 */
import Link from "next/link";

import type { components } from "@/api/esquema";
import { DateField } from "@/components/date-field";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { Insignia, type DatosInsignia } from "@/components/status-badge";
import { boton, columna } from "@/components/ui/variantes";
import { dosDigitos, fecha, pesos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";

export type SorteoResumen = components["schemas"]["SorteoResumen"];
export type SorteoPublico = components["schemas"]["SorteoPublico"];
type Modalidad = components["schemas"]["ModalidadPublica"];
type FuentePublica = components["schemas"]["FuentePublica"];

/** [005] RN-05, AC-6.6, ui/patrones.md § 4.5: la completitud como insignia (igual que
 * `resultados.consultas.insignia_completitud` de Django). */
export function insigniaCompletitud(completitud: { codigo: string; texto: string }): DatosInsignia {
  return completitud.codigo === "COMPLETO"
    ? { texto: completitud.texto, variante: "success", icono: "circle-check" }
    : { texto: completitud.texto, variante: "neutral", icono: "circle-dashed" };
}

export function Bolillas({
  numeros,
  rotulo,
  grande = false,
  acertados,
}: {
  numeros: number[];
  rotulo?: string;
  /** [005] AC-9.8: solo en "Últimos resultados". */
  grande?: boolean;
  /** 16/12/2026: los de la combinación simulada, marcados como en la comparación de una jugada
   * (`bolilla--acertada` y "(acertado)" para lectores). */
  acertados?: readonly number[];
}) {
  return (
    <ul className="numeros" aria-label={rotulo ?? msg("rot.numeros_bolillas")}>
      {numeros.map((n) => {
        const acertado = acertados?.includes(n) ?? false;
        const clase = grande ? "bolilla bolilla--grande" : "bolilla";
        return (
          <li key={n} className={acertado ? `${clase} bolilla--acertada` : clase}>
            {dosDigitos(n)}
            {acertado ? <span className="visualmente-oculto"> {msg("rot.acertado")}</span> : null}
          </li>
        );
      })}
    </ul>
  );
}

/** `templates/resultados/_listado.html` ([005] T122, AC-5.6, AC-6.6): el primer dato (el sorteo) es
 * el enlace al detalle, sin "Ver detalle →", y la completitud es una insignia. */
export function ListadoSorteos({ sorteos }: { sorteos: SorteoResumen[] }) {
  return (
    <div className="overflow-x-auto rounded-card border border-border bg-surface max-md:overflow-visible max-md:border-0 max-md:bg-transparent">
      <table className="apilable">
        <caption className="visualmente-oculto">{msg("rot.caption_sorteos")}</caption>
        <thead>
          <tr>
            <th scope="col" className={columna({ tipo: "numero" })}>
              {msg("rot.sorteo")}
            </th>
            <th scope="col" className={columna({ tipo: "fecha" })}>
              {msg("rot.fecha_del_sorteo")}
            </th>
            <th scope="col" className={columna({ tipo: "estado" })}>
              {msg("rot.estado")}
            </th>
          </tr>
        </thead>
        <tbody>
          {sorteos.map((s) => (
            <tr key={s.numero}>
              <td
                data-tipo="numero"
                data-rotulo={msg("rot.sorteo")}
                className={columna({ tipo: "numero", className: "font-semibold" })}
              >
                <Link href={`/resultados/${s.numero}/`}>
                  {msg("rot.numero_sorteo", { numero: s.numero })}
                </Link>
              </td>
              <td
                data-tipo="fecha"
                data-rotulo={msg("rot.fecha_del_sorteo")}
                className={columna({ tipo: "fecha" })}
              >
                {fecha(s.fecha)}
              </td>
              <td
                data-tipo="estado"
                data-rotulo={msg("rot.estado")}
                className={columna({ tipo: "estado" })}
              >
                <Insignia {...insigniaCompletitud(s.completitud)} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** `templates/resultados/_busqueda_form.html` ([005] T122, AC-7.1, ui/patrones.md § 5.1): un solo
 * bloque con los dos campos y un botón con nombre propio por campo. */
export function BusquedaForm({
  numero = "",
  fechaBuscada = "",
  errorFecha,
}: {
  numero?: string;
  fechaBuscada?: string;
  errorFecha?: string;
}) {
  return (
    <SeccionDetalle id="titulo-buscar" titulo={msg("rot.buscar_sorteo")}>
      <div
        className="flex flex-col gap-4 md:flex-row md:flex-wrap md:items-end md:gap-6"
        data-busqueda=""
      >
        <form
          method="get"
          action="/resultados/buscar/"
          className="flex max-w-full min-w-0 flex-wrap items-end gap-3"
          role="search"
          aria-label={msg("rot.buscar_por_numero")}
          noValidate
        >
          <div className="campo">
            <label htmlFor="buscar-numero">{msg("rot.numero_de_sorteo")}</label>
            <input
              type="text"
              id="buscar-numero"
              name="numero"
              inputMode="numeric"
              autoComplete="off"
              defaultValue={numero}
            />
          </div>
          <button
            data-variante="secundario"
            type="submit"
            className={boton({ variante: "secundario" })}
          >
            <span data-texto-boton="">{msg("rot.boton_buscar_numero")}</span>
          </button>
        </form>
        <form
          method="get"
          action="/resultados/buscar/"
          className="flex max-w-full min-w-0 flex-wrap items-end gap-3"
          role="search"
          aria-label={msg("rot.buscar_por_fecha")}
          noValidate
        >
          <DateField
            campo={{
              id: "buscar-fecha",
              nombre: "fecha",
              etiqueta: msg("rot.fecha_del_sorteo"),
              valor: fechaBuscada,
              error: errorFecha,
            }}
          />
          <button
            data-variante="secundario"
            type="submit"
            className={boton({ variante: "secundario" })}
          >
            <span data-texto-boton="">{msg("rot.boton_buscar_fecha")}</span>
          </button>
        </form>
      </div>
    </SeccionDetalle>
  );
}

function textoFuente(
  fuente: FuentePublica,
  conFecha: "rot.fuente_consultada" | "rot.fuente_premios_consultada",
) {
  const sola = conFecha === "rot.fuente_consultada" ? "rot.fuente_sola" : "rot.fuente_premios_sola";
  return fuente.fecha_consulta
    ? msg(conFecha, { fuente: fuente.descripcion, fecha: fecha(fuente.fecha_consulta) })
    : msg(sola, { fuente: fuente.descripcion });
}

/** `templates/resultados/_marcas_publicas.html` ([005] RN-05, T107): marcas como insignias. */
function Marcas({ revision, corregido }: { revision: boolean; corregido: string | null }) {
  if (!revision && !corregido) return null;
  return (
    <p className="m-0 flex flex-wrap gap-2">
      {revision ? (
        <Insignia texto={msg("rot.en_revision")} variante="warning" icono="triangle-alert" />
      ) : null}
      {corregido ? (
        <Insignia
          texto={msg("rot.corregido_el", { fecha: fecha(corregido) })}
          variante="info"
          icono="info"
        />
      ) : null}
    </p>
  );
}

/** `templates/resultados/_pendiente.html`: dato todavía no publicado (insignia neutral). */
function Pendiente({ texto }: { texto: string }) {
  return (
    <p className="m-0">
      <Insignia texto={texto} variante="neutral" icono="circle-dashed" />
    </p>
  );
}

function Ganadores({ n }: { n: number | null }) {
  if (n === null) return <>{msg("rot.no_disponible")}</>;
  return <>{n === 1 ? msg("rot.un_ganador") : msg("rot.n_ganadores", { n })}</>;
}

/** `templates/resultados/_modalidad.html` ([005] T107, AC-6.5, RN-07): SeccionDetalle con los
 * números (o el conjunto de Premio Extra) y los premios en una tabla: categorías en filas, datos en
 * columnas (cifras a la derecha); a 360 px, una tarjeta por categoría. */
export function SeccionModalidad({
  m,
  acertados,
}: {
  m: Modalidad;
  /** 16/12/2026: la combinación simulada (detalle abierto desde la Simulación). */
  acertados?: readonly number[];
}) {
  const premiosPublicados =
    m.estado_premios.codigo === "PUBLICADO" || m.estado_premios.codigo === "EN_REVISION";
  const conPozo = m.categorias.some((c) => c.pozo_vacante_acumulado !== null);
  return (
    <SeccionDetalle
      id={`titulo-${m.slug}`}
      ancla={`modalidad-${m.slug}`}
      titulo={m.nombre}
      sinTraducir
    >
      {m.es_premio_extra ? (
        m.conjunto ? (
          <>
            <h3 className="m-0 text-lg">{msg("rot.conjunto_premio_extra")}</h3>
            <p className="m-0 text-sm text-muted-foreground">
              {msg("rot.conjunto_explicacion", { n: m.conjunto.length })}
            </p>
            <Bolillas
              numeros={m.conjunto}
              rotulo={msg("rot.conjunto_premio_extra")}
              acertados={acertados}
            />
            <Marcas revision={m.revision_numeros} corregido={m.corregido_numeros} />
          </>
        ) : (
          <Pendiente texto={m.estado_numeros.texto} />
        )
      ) : m.numeros ? (
        <>
          <Bolillas
            numeros={m.numeros}
            rotulo={msg("rot.numeros_ganadores")}
            acertados={acertados}
          />
          <Marcas revision={m.revision_numeros} corregido={m.corregido_numeros} />
          {m.fuente_numeros ? (
            <p className="m-0 text-sm text-muted-foreground">
              {textoFuente(m.fuente_numeros, "rot.fuente_consultada")}
            </p>
          ) : null}
        </>
      ) : (
        <Pendiente texto={m.estado_numeros.texto} />
      )}

      <h3 className="m-0 text-lg">{msg("rot.premios")}</h3>
      {premiosPublicados ? (
        <>
          <Marcas revision={m.revision_premios} corregido={m.corregido_premios} />
          <div className="rounded-card border border-border bg-surface max-md:border-0 max-md:bg-transparent">
            <table className="apilable" data-premios="">
              <caption className="visualmente-oculto">
                {msg("rot.premios")}: {m.nombre}
              </caption>
              <thead>
                <tr>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("rot.adm_categoria")}
                  </th>
                  <th scope="col" className={columna({ tipo: "texto" })}>
                    {msg("rot.aciertos_condicion")}
                  </th>
                  <th scope="col" className={columna({ tipo: "cifra" })}>
                    {msg("rot.ganadores")}
                  </th>
                  <th scope="col" className={columna({ tipo: "cifra" })}>
                    {msg("rot.importe_categoria")}
                  </th>
                  <th scope="col" className={columna({ tipo: "cifra" })}>
                    {msg("rot.importe_individual")}
                  </th>
                  {conPozo ? (
                    <th scope="col" className={columna({ tipo: "cifra" })}>
                      {msg("rot.pozo_vacante")}
                    </th>
                  ) : null}
                </tr>
              </thead>
              <tbody>
                {m.categorias.map((c) => (
                  <tr key={c.codigo}>
                    <th
                      scope="row"
                      data-rotulo={msg("rot.adm_categoria")}
                      className={columna({ tipo: "texto", className: "font-semibold" })}
                    >
                      {c.nombre}
                    </th>
                    <td
                      data-tipo="texto"
                      data-rotulo={msg("rot.aciertos_condicion")}
                      className={columna({ tipo: "texto" })}
                    >
                      {c.condicion}
                    </td>
                    <td
                      data-tipo="cifra"
                      data-rotulo={msg("rot.ganadores")}
                      className={columna({ tipo: "cifra" })}
                    >
                      <Ganadores n={c.ganadores} />
                    </td>
                    <td
                      data-tipo="cifra"
                      data-rotulo={msg("rot.importe_categoria")}
                      className={columna({ tipo: "cifra" })}
                    >
                      {c.importe_categoria === null
                        ? msg("rot.no_disponible")
                        : pesos(c.importe_categoria)}
                    </td>
                    <td
                      data-tipo="cifra"
                      data-rotulo={msg("rot.importe_individual")}
                      className={columna({ tipo: "cifra" })}
                    >
                      {c.importe_individual === null
                        ? msg("rot.premios_pendientes")
                        : pesos(c.importe_individual)}
                    </td>
                    {conPozo ? (
                      <td
                        data-tipo="cifra"
                        data-rotulo={msg("rot.pozo_vacante")}
                        className={columna({ tipo: "cifra" })}
                      >
                        {c.pozo_vacante_acumulado === null ? null : pesos(c.pozo_vacante_acumulado)}
                      </td>
                    ) : null}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {m.fuente_premios ? (
            <p className="m-0 text-sm text-muted-foreground">
              {textoFuente(m.fuente_premios, "rot.fuente_premios_consultada")}
            </p>
          ) : null}
        </>
      ) : (
        <Pendiente texto={msg("rot.premios_pendientes")} />
      )}
    </SeccionDetalle>
  );
}
