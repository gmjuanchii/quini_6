/**
 * Revisar y publicar un bloque en Next.js ([001] AC-2.5 a AC-2.12, RN-17, RN-22; [003] FR-041,
 * pantalla 6; [005] HU-03, T069): el mismo contenido que `templates/resultados/admin/publicar.html`,
 * con `GET /api/v1/admin/sorteos/{numero}/{modalidad}/{bloque}/publicar/` (lo que impide publicar y
 * lo que exige confirmación): ruta hasta el sorteo, "Volver" a su panel y una sola Confirmacion con
 * la información a publicar, el origen, la comparación, las advertencias y las casillas. Publicar lo
 * decide Django; sus errores se ven en la misma tarjeta (`FormularioPublicar`).
 */
import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";

import { llamarApi } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { ComparacionValores } from "@/components/comparacion-valores";
import { Confirmacion } from "@/components/confirmacion";
import type { Dato } from "@/components/lista-datos";
import { PageHeader } from "@/components/page-header";
import { PanelOrigen } from "@/components/panel-origen";
import { dosDigitos, fecha, pesos } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { rutaActual, verificarRespuesta } from "@/lib/sesion";

import { enviarAdmin } from "../../../../acciones";
import { API, BASE, tokenCsrf } from "../../../../_componentes/comunes";
import {
  CasillasPublicar,
  ErroresPublicar,
  FormularioPublicar,
} from "../../../../_componentes/formulario-publicar";

type Revision = components["schemas"]["RevisionPublicacion"];
type Props = { params: Promise<{ numero: string; modalidad: string; bloque: string }> };

export const metadata: Metadata = { title: msg("rot.adm_publicar") };

function importe(valor: string | null) {
  return valor === null ? msg("rot.adm_no_disponible") : pesos(valor);
}

export default async function Publicar({ params }: Props) {
  const { numero: n, modalidad, bloque } = await params;
  const numero = Number(n) || 0;
  const ruta = `${API}/${numero}/${modalidad}/${bloque}/publicar/`;
  const { response, datos } = await llamarApi("GET", ruta);
  if (response.status === 404) notFound();
  if (response.status === 422) redirect(`${BASE}/${numero}/`); // nada en Borrador u Observado
  await verificarRespuesta(response);
  const r = datos as Revision;
  const panel = `${BASE}/${numero}/`;
  const nombreBloque = (
    bloque === "numeros" ? msg("rot.numeros") : msg("rot.premios")
  ).toLowerCase();
  const accion = r.es_correccion ? msg("rot.adm_publicar_correccion") : msg("rot.adm_publicar");
  const datosFuente: Dato[] = [
    { rotulo: msg("rot.fuente"), valor: r.fuente_descripcion || msg("rot.adm_sin_registrar") },
  ];
  if (r.fuente_fecha_consulta) {
    datosFuente.push({
      rotulo: msg("rot.adm_fecha_fuente"),
      valor: fecha(r.fuente_fecha_consulta),
    });
  }
  if (r.es_correccion) {
    datosFuente.push({
      rotulo: msg("rot.adm_motivo_correccion"),
      valor: r.motivo_correccion,
      usuario: true,
    });
  }
  const csrf = await tokenCsrf();
  const siguiente = await rutaActual();
  const enviar = enviarAdmin.bind(null, { metodo: "POST", ruta, exito: panel });
  return (
    <>
      <PageHeader
        conTitulo={false}
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: `${BASE}/` },
          { texto: msg("rot.sorteo_numero", { numero }), href: panel },
          {
            texto: msg("rot.adm_publicar_titulo", {
              accion,
              bloque: nombreBloque,
              modalidad: r.modalidad.nombre,
            }),
          },
        ]}
      />
      <Confirmacion
        titulo={msg("rot.adm_publicar_pregunta", {
          bloque: nombreBloque,
          modalidad: r.modalidad.nombre,
        })}
        datos={datosFuente}
        consecuencia={
          r.bloqueantes.length > 0
            ? { variante: "danger", texto: msg("rot.adm_errores_publicar"), lista: r.bloqueantes }
            : { variante: "info", texto: msg("rot.adm_sin_bloqueantes") }
        }
        accion={{
          texto: accion,
          variante: "principal",
          trabajando: msg("form.trabajando_publicar"),
        }}
        cancelar={panel}
        formulario={(contenido) => (
          <FormularioPublicar
            accion={enviar}
            formulario={r.formulario}
            csrf={csrf}
            siguiente={siguiente}
          >
            {contenido}
          </FormularioPublicar>
        )}
      >
        <ErroresPublicar />
        <section className="flex flex-col gap-3" aria-labelledby="info-publicar">
          <h2 id="info-publicar" className="m-0 text-lg">
            {msg("rot.adm_info_publicar")}
          </h2>
          {bloque === "numeros" ? (
            <ul className="numeros">
              {r.numeros.map((x) => (
                <li key={x} className="bolilla">
                  {dosDigitos(x)}
                </li>
              ))}
            </ul>
          ) : (
            <>
              {r.sin_ganadores ? (
                <p className="m-0">{msg("rot.adm_categoria_ganadora_sin")}</p>
              ) : r.aciertos_categoria_ganadora !== null &&
                r.aciertos_categoria_ganadora !== undefined ? (
                <p className="m-0">
                  {msg("rot.adm_categoria_ganadora", { n: r.aciertos_categoria_ganadora })}
                </p>
              ) : null}
              <table className="apilable">
                <thead>
                  <tr>
                    <th scope="col">{msg("rot.adm_categoria")}</th>
                    <th scope="col" className="a-la-derecha">
                      {msg("rot.ganadores")}
                    </th>
                    <th scope="col" className="a-la-derecha">
                      {msg("rot.adm_importe_destinado")}
                    </th>
                    <th scope="col" className="a-la-derecha">
                      {msg("rot.adm_importe_individual")}
                    </th>
                    <th scope="col" className="a-la-derecha">
                      {msg("rot.pozo_vacante")}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {r.categorias.map((c) => (
                    <tr key={c.nombre}>
                      <th scope="row">{c.nombre}</th>
                      <td data-rotulo={msg("rot.ganadores")} className="cifras a-la-derecha">
                        {c.ganadores ?? msg("rot.adm_no_disponible")}
                      </td>
                      <td
                        data-rotulo={msg("rot.adm_importe_destinado")}
                        className="cifras a-la-derecha"
                      >
                        {importe(c.importe_categoria)}
                      </td>
                      <td
                        data-rotulo={msg("rot.adm_importe_individual")}
                        className="cifras a-la-derecha"
                      >
                        {importe(c.importe_individual)}
                      </td>
                      <td data-rotulo={msg("rot.pozo_vacante")} className="cifras a-la-derecha">
                        {importe(c.pozo_vacante_acumulado)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
          {/* [004] FR-018, FR-019, AC-2.2, AC-2.3: origen abierto y comparación. */}
          {r.origen ? <PanelOrigen origen={r.origen} abierto /> : null}
          {r.comparacion ? <ComparacionValores filas={r.comparacion} /> : null}
        </section>
        <CasillasPublicar
          advertencias={r.advertencias}
          ayudaFinal={r.bloqueantes.length > 0 ? msg("admin.corregir_bloqueantes") : undefined}
        />
      </Confirmacion>
    </>
  );
}
