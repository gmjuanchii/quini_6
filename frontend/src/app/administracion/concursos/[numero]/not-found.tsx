/**
 * [004] AC-9.9, T195: un sorteo inexistente (o eliminado en otra pestaña) en Administración, como
 * `templates/resultados/admin/no_existe.html`: "El sorteo ya no existe." y "Volver a sorteos". Como
 * no queda registro de lo eliminado (RN-25), el texto es el mismo para un sorteo que nunca existió.
 */
import { BackLink } from "@/components/back-link";
import { RutaNavegacion } from "@/components/ruta-navegacion";
import { msg } from "@/lib/mensajes";
import { LISTADO_SORTEOS } from "@/lib/volver";

export default function SorteoInexistente() {
  return (
    <>
      <RutaNavegacion
        niveles={[
          { texto: msg("adm.titulo"), href: "/administracion/" },
          { texto: msg("adm.opcion_sorteos"), href: LISTADO_SORTEOS },
        ]}
      />
      <h1>{msg("eliminar.no_existe")}</h1>
      <BackLink href={LISTADO_SORTEOS} texto={msg("listado.volver")} />
    </>
  );
}
