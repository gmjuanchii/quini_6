/**
 * "Página inexistente" completa en el HTML ([005] AC-1.5, UX-PAR-01, NFR-003). `proxy.ts` reescribe
 * aquí, con estado 404, el detalle de un sorteo que Django informa inexistente: Next.js 16 responde
 * un `notFound()` lanzado en una página con un armazón que solo se completa con scripts (el mismo
 * motivo de `acceso/sin-permisos/`). Mismo diseño y texto que `app/not-found.tsx` y
 * `templates/404.html`.
 */
import type { Metadata } from "next";

import { PaginaDeError } from "@/components/sin-permisos";
import { msg } from "@/lib/mensajes";

export const metadata: Metadata = { title: msg("gral.titulo_pagina_inexistente") };

export default function NoEncontrada() {
  return <PaginaDeError titulo="gral.titulo_pagina_inexistente" texto="gral.pagina_inexistente" />;
}
