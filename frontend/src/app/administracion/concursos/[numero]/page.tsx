/**
 * Panel de un sorteo en Next.js ([001] US2, US7; [003] FR-041, pantalla 6): el mismo contenido que
 * `templates/resultados/admin/panel.html`, con `GET /api/v1/admin/sorteos/{numero}/`. Las acciones
 * de cada bloque son las que informa Django (`acciones`); observar, poner o quitar la revisión y
 * corregir piden un motivo en un `<details>` (funciona sin scripts). [005] HU-06, T116: patrón
 * Detalle (PageHeader, una SeccionDetalle por modalidad, una fila por bloque) y el paso siguiente
 * como principal solo si la API dice que el bloque está listo (`listo_para_avanzar`).
 */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { insigniaCompletitud } from "@/app/resultados/_componentes/resultados";
import { Callout } from "@/components/callout";
import { ComparacionValores } from "@/components/comparacion-valores";
import { EmptyState } from "@/components/empty-state";
import { PageHeader } from "@/components/page-header";
import { PanelOrigen } from "@/components/panel-origen";
import { SeccionDetalle } from "@/components/seccion-detalle";
import { Insignia, InsigniaRevision } from "@/components/status-badge";
import { boton } from "@/components/ui/variantes";
import { dosDigitos, fecha, fechaHora } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { rutaActual } from "@/lib/sesion";
import { cn } from "@/lib/utils";
import { rutaVolver } from "@/lib/volver";

import { enviarAdmin } from "../acciones";
import { AccionesBloque } from "../_componentes/acciones-bloque";
import {
  API,
  BASE,
  leerAdmin,
  tokenCsrf,
  type BloqueAdmin,
  type PanelSorteo,
} from "../_componentes/comunes";
import type { Formulario } from "../_componentes/estado";
import { EstadoBloque } from "../_componentes/estado-bloque";
import { FormularioDjango } from "../_componentes/formulario-django";

type Props = { params: Promise<{ numero: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: msg("rot.sorteo_numero", { numero: (await params).numero }) };
}

function Bolillas({ numeros, rotulo }: { numeros: number[]; rotulo: string }) {
  return (
    <ul className="numeros" aria-label={rotulo}>
      {numeros.map((n) => (
        <li key={n} className="bolilla">
          {dosDigitos(n)}
        </li>
      ))}
    </ul>
  );
}

function motivo(etiqueta: string, conFuente = false): Formulario {
  const campos: Formulario["campos"] = [
    {
      nombre: "motivo",
      etiqueta,
      tipo: "textarea",
      valor: "",
      opciones: [],
      requerido: true,
      errores: [],
    },
  ];
  if (conFuente) {
    campos.push(
      {
        nombre: "fuente_descripcion",
        etiqueta: msg("rot.adm_fuente_correccion"),
        tipo: "text",
        valor: "",
        opciones: [],
        requerido: true,
        errores: [],
      },
      {
        nombre: "fuente_fecha_consulta",
        etiqueta: msg("rot.adm_fecha_fuente"),
        tipo: "date",
        valor: "",
        opciones: [],
        requerido: true,
        errores: [],
      },
    );
  }
  return { campos, filas: [], errores: [] };
}

async function Bloque({ numero, slug, b }: { numero: number; slug: string; b: BloqueAdmin }) {
  const url = `${BASE}/${numero}/${slug}/${b.bloque}`;
  const api = `${API}/${numero}/${slug}/${b.bloque}`;
  const panel = `${BASE}/${numero}/`;
  const csrf = await tokenCsrf();
  const siguiente = await rutaActual();
  // Como la vista HTML: al iniciar una corrección se va al formulario del bloque; lo demás, al panel.
  const accion = (operacion: string) =>
    enviarAdmin.bind(null, {
      metodo: "POST",
      ruta: `${api}/${operacion}/`,
      exito: operacion === "corregir" ? `${url}/` : panel,
    });
  const motivoForm = (
    operacion: string,
    titulo: string,
    rotulo: string,
    textoBoton: string,
    conFuente = false,
  ) => (
    // Una instancia por operación: al cambiar las acciones del bloque no se reutiliza el formulario
    // (ni el estado) de otra.
    <details key={operacion}>
      {/* [005] AC-4.2, R-22, T080: el disparador se ve como botón secundario de 44 px. */}
      <summary
        data-motivo=""
        data-variante="secundario"
        className={boton({ variante: "secundario" })}
      >
        {titulo}
      </summary>
      <FormularioDjango
        accion={accion(operacion)}
        formulario={motivo(rotulo, conFuente)}
        boton={textoBoton}
        trabajando={msg("form.trabajando_guardar")}
        variante="secundario"
        csrf={csrf}
        siguiente={siguiente}
        className="max-w-xl border-0 p-0 shadow-none"
        prefijo={`${slug}-${b.bloque}-${operacion}`}
      />
    </details>
  );
  const t = b.trabajo;
  // [005] AC-6.2, AC-6.3, T116: una fila por bloque (no una tarjeta), como panel.html.
  return (
    <div
      className="bloque-panel flex flex-col gap-3 border-t border-border py-4 first:border-t-0 first:pt-0"
      data-bloque={b.bloque}
      data-listo={b.listo_para_avanzar ? "true" : "false"}
    >
      <h3 className="m-0 flex flex-wrap items-center gap-2 text-lg">
        <span>{b.nombre}</span>{" "}
        <EstadoBloque estado={b.estado} correccionEnPreparacion={b.correccion_en_preparacion} />
      </h3>
      {b.vigente ? (
        <>
          <p className="m-0 text-sm text-muted-foreground">
            {b.vigente.fuente_descripcion
              ? msg("rot.adm_publicado_el_fuente", {
                  fecha_hora: fechaHora(b.vigente.publicada_en),
                  fuente: b.vigente.fuente_descripcion,
                })
              : msg("rot.adm_publicado_el", { fecha_hora: fechaHora(b.vigente.publicada_en) })}
          </p>
          {b.bloque === "numeros" ? (
            <Bolillas numeros={b.vigente.numeros} rotulo={msg("rot.adm_numeros_publicados")} />
          ) : null}
        </>
      ) : null}
      {b.en_revision ? (
        <Callout
          variante="warning"
          texto={msg("rot.adm_en_revision_motivo", { motivo: b.motivo_revision })}
        />
      ) : null}
      {t ? (
        <>
          <p className="m-0">
            {msg("rot.adm_actualizado", {
              estado: t.es_correccion ? msg("rot.adm_correccion_preparacion") : b.estado.texto,
              fecha_hora: fechaHora(t.actualizada_en),
            })}
          </p>
          {b.bloque === "numeros" ? (
            <Bolillas numeros={t.numeros} rotulo={msg("rot.adm_numeros_preparacion")} />
          ) : null}
          {t.estado === "OBSERVADO" ? (
            <Callout
              variante="danger"
              texto={msg("rot.adm_observado_motivo", { motivo: t.motivo_observacion })}
            />
          ) : null}
        </>
      ) : null}
      {/* [004] FR-018, FR-019: origen del archivo y comparación con lo publicado. */}
      {b.origen ? <PanelOrigen origen={b.origen} /> : null}
      {b.comparacion ? <ComparacionValores filas={b.comparacion} /> : null}
      {/* [005] AC-6.2, RN-01: el paso siguiente es el único principal del bloque, solo si está listo. */}
      <div className="flex flex-col gap-2 md:flex-row md:flex-wrap md:items-center">
        <AccionesBloque b={b} url={url} />
        {b.acciones.includes("resolver") ? (
          <FormularioDjango
            accion={accion("resolver")}
            formulario={{ campos: [], filas: [], errores: [] }}
            boton={msg("rot.adm_resolver")}
            trabajando={msg("form.trabajando_guardar")}
            variante="secundario"
            csrf={csrf}
            siguiente={siguiente}
            className="my-0 max-w-xl border-0 p-0 shadow-none"
          />
        ) : null}
      </div>
      {b.acciones.includes("observar") &&
        motivoForm(
          "observar",
          msg("rot.adm_marcar_observado"),
          msg("rot.adm_motivo_observacion"),
          msg("rot.adm_observar"),
        )}
      {b.acciones.includes("revision") &&
        motivoForm(
          "revision",
          msg("rot.adm_marcar_revision"),
          msg("rot.adm_motivo_revision"),
          msg("rot.adm_marcar_revision"),
        )}
      {b.acciones.includes("quitar_revision") &&
        motivoForm(
          "quitar-revision",
          msg("rot.adm_quitar_revision"),
          msg("rot.adm_motivo_quitar"),
          msg("rot.adm_quitar_revision"),
        )}
      {b.acciones.includes("corregir") &&
        motivoForm(
          "corregir",
          msg("rot.adm_corregir"),
          msg("rot.adm_motivo_correccion"),
          msg("rot.adm_iniciar_correccion"),
          true,
        )}
    </div>
  );
}

export default async function Panel({
  params,
  searchParams,
}: Props & { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const numero = Number((await params).numero) || 0;
  // [004] AC-6.7, R-21: "Volver a sorteos" vuelve al listado con sus filtros y su página.
  const sp = await searchParams;
  const volver = rutaVolver(Array.isArray(sp.volver) ? sp.volver[0] : sp.volver);
  const p = await leerAdmin<PanelSorteo>(`/${numero}/`);
  if (!p) notFound();
  const accionEncabezado = (href: string, texto: string) => (
    <Link
      key={href}
      data-variante="secundario"
      className={cn(boton({ variante: "secundario" }), "w-full md:w-auto")}
      href={href}
    >
      {texto}
    </Link>
  );
  // [005] HU-06, T116 (ui/patrones.md § 3.2 y § 5.3): el mismo marcado que panel.html.
  return (
    <>
      <PageHeader
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: volver },
          { texto: msg("rot.sorteo_numero", { numero }) },
        ]}
        insignia={p.revision ? <InsigniaRevision revision={p.revision} /> : undefined}
        datos={[
          { rotulo: msg("rot.fecha_del_sorteo"), valor: fecha(p.fecha) },
          {
            rotulo: msg("rot.estado"),
            valor: <Insignia {...insigniaCompletitud(p.completitud)} />,
          },
        ]}
        acciones={[
          accionEncabezado(`${BASE}/${numero}/modificar/`, msg("rot.adm_modificar_sorteo")),
          accionEncabezado(`${BASE}/${numero}/historial/`, msg("rot.adm_ver_historial")),
          accionEncabezado(`/resultados/${numero}/`, msg("rot.adm_ver_publica")),
        ]}
      />
      <p className="m-0 text-sm text-muted-foreground">
        {p.admite_jugadas ? msg("rot.adm_admite_jugadas") : msg("rot.adm_no_admite_jugadas")}
      </p>
      {p.filas.length > 0 ? (
        p.filas.map((f) => (
          <SeccionDetalle
            key={f.modalidad.slug}
            id={`mod-${f.modalidad.slug}`}
            titulo={f.modalidad.nombre}
          >
            {f.modalidad.tiene_extraccion_propia ? null : (
              <p className="m-0 text-sm text-muted-foreground">
                {msg("rot.adm_premio_extra_explicacion")}
              </p>
            )}
            <div className="flex flex-col">
              {f.bloques.map((b) => (
                <Bloque key={b.bloque} numero={numero} slug={f.modalidad.slug} b={b} />
              ))}
            </div>
          </SeccionDetalle>
        ))
      ) : (
        // [005] AC-6.9, T112: el estado vacío común en lugar del texto suelto en una tarjeta.
        <EmptyState icono="circle-dashed" titulo={msg("rot.adm_sin_modalidades")} />
      )}
    </>
  );
}
