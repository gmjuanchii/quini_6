/**
 * Enlaces de un bloque del panel del sorteo ([005] AC-6.2, RN-01, T116; ui/patrones.md § 5.3):
 * "Editar" (o "Cargar") siempre secundario y el paso siguiente ("Revisar y publicar" o "Publicar
 * corrección") como único principal del bloque, solo si la API dice que está listo para avanzar
 * (`listo_para_avanzar`, contracts/api.md § 2.5: Next.js no lo calcula, R-04). Mismo marcado que
 * la fila de acciones de `templates/resultados/admin/panel.html`.
 */
import Link from "next/link";

import { boton } from "@/components/ui/variantes";
import { msg } from "@/lib/mensajes";
import { cn } from "@/lib/utils";

import type { BloqueAdmin } from "./comunes";

const ANCHO = "w-full md:w-auto";

export function AccionesBloque({ b, url }: { b: BloqueAdmin; url: string }) {
  const editar = b.acciones.includes("editar");
  const siguiente = b.listo_para_avanzar ? "principal" : "secundario";
  return (
    <>
      {editar || b.acciones.includes("cargar") ? (
        <Link
          data-variante="secundario"
          className={cn(boton({ variante: "secundario" }), ANCHO)}
          href={`${url}/`}
        >
          {editar ? msg("rot.editar") : msg("rot.adm_cargar")}
        </Link>
      ) : null}
      {b.acciones.includes("publicar") ? (
        <Link
          data-variante={siguiente}
          className={cn(boton({ variante: siguiente }), ANCHO)}
          href={`${url}/publicar/`}
        >
          {b.trabajo?.es_correccion
            ? msg("rot.adm_publicar_correccion")
            : msg("rot.adm_revisar_publicar")}
        </Link>
      ) : null}
    </>
  );
}
