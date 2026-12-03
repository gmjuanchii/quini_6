/**
 * Confirmación de eliminación de una extracción ([002] AC-1.18; [003] AC-2.3 a AC-2.6, FR-008,
 * FR-009; [005] HU-03, T066): el mismo contenido que `templates/extracciones/_eliminar_contenido.html`.
 * Lo usan la página aparte (sin scripts) y el diálogo de la ruta interceptada (con scripts).
 * "Cancelar" tiene el foco inicial; "Eliminar" es destructivo, con icono. Sin "Deshacer" (D-03).
 */
import { redirect } from "next/navigation";

import { apiServidor } from "@/api/servidor";
import type { components } from "@/api/esquema";
import { Confirmacion } from "@/components/confirmacion";
import type { Nivel } from "@/components/page-header";
import { nuevaClaveIdempotencia } from "@/lib/acciones";
import { fecha, fechaHora } from "@/lib/formato";
import { msg } from "@/lib/mensajes";
import { verificarRespuesta } from "@/lib/sesion";

import { eliminarExtraccion } from "../acciones";

export const LISTADO = "/administracion/extracciones/";

type Extraccion = components["schemas"]["Extraccion"];

/** La extracción a eliminar; si ya no existe o sigue en curso, avisa y vuelve al listado (como
 * la vista HTML de Django). */
export async function extraccionAEliminar(id: string): Promise<Extraccion> {
  const api = await apiServidor();
  const { data, response } = await api.GET("/api/v1/extracciones/{id}/", {
    params: { path: { id: Number(id) || 0 } },
  });
  // El aviso lo agrega `avisar/route.ts` (no mientras se dibuja la página, FR-043).
  if (response.status === 404) redirect(`${LISTADO}avisar/?clave=ext.no_existe`);
  await verificarRespuesta(response);
  if (!data) throw new Error("La API de extracciones no respondió");
  if (!data.eliminable) redirect(`${LISTADO}avisar/?clave=ext.eliminar_en_curso`);
  return data;
}

/** Ruta hasta el detalle de la extracción ([005] T066, ui/patrones.md § 3.5 y § 4.6). */
export function nivelesEliminar(e: Extraccion): Nivel[] {
  return [
    { texto: msg("adm.titulo"), href: "/administracion/" },
    { texto: msg("ext.titulo"), href: LISTADO },
    {
      texto: msg("ext.titulo_detalle", { fecha_hora: fechaHora(e.iniciada_en) }),
      href: `${LISTADO}${e.id}/`,
    },
    { texto: msg("ext.eliminar_titulo") },
  ];
}

/** La Confirmacion ([005] RN-09, T066): la misma en la página aparte y, como `children`, en el
 * diálogo. Mismo marcado que `templates/extracciones/_eliminar_contenido.html`. */
export function ConfirmacionEliminar({ e }: { e: Extraccion }) {
  const desde = fecha(e.desde);
  const hasta = fecha(e.hasta);
  return (
    <Confirmacion
      titulo={msg("ext.eliminar_pregunta", { fecha_hora: fechaHora(e.iniciada_en) })}
      datos={[
        { rotulo: msg("rot.ejecutada_por"), valor: e.creada_por, usuario: true },
        {
          rotulo: msg("rot.periodo_consultado"),
          valor: msg("rot.periodo_rango", { desde, hasta }),
        },
      ]}
      consecuencia={{
        variante: "danger",
        texto: msg("ext.eliminar_confirmar", { desde, hasta }),
        detalle: msg("ext.eliminar_consecuencias"),
      }}
      accion={{
        texto: msg("ext.eliminar"),
        variante: "destructivo",
        icono: "trash-2",
        trabajando: msg("form.trabajando_eliminar"),
      }}
      cancelar={`${LISTADO}${e.id}/`}
      accionFormulario={eliminarExtraccion.bind(null, e.id)}
    >
      <input type="hidden" name="clave_idempotencia" value={nuevaClaveIdempotencia()} />
    </Confirmacion>
  );
}
