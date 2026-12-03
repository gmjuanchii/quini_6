/**
 * Logotipo provisional ([003] RN-08, P-02): el mismo SVG de `ui/marca/logotipo.svg`, en línea para
 * que tome el color del tema con `currentColor` (como `{% marca "logotipo" %}` en Django).
 * [005] AC-1.9: imagen llamada como su texto visible ("QUINI_6"); el isotipo "Q6" queda oculto.
 */
import { msg } from "@/lib/mensajes";

export function Logotipo({ className }: { className?: string }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 124 32"
      role="img"
      aria-label={msg("nav.logotipo")}
      focusable="false"
      className={className}
    >
      <rect width="32" height="32" rx="8" fill="currentColor" />
      <text
        x="16"
        y="22"
        textAnchor="middle"
        fontFamily="system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
        fontSize="15"
        fontWeight="800"
        style={{ fill: "var(--color-primary-foreground, #ffffff)" }}
        aria-hidden="true"
      >
        Q6
      </text>
      <text
        x="40"
        y="22.5"
        fontFamily="system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
        fontSize="19"
        fontWeight="800"
        letterSpacing="-0.3"
        fill="currentColor"
      >
        QUINI_6
      </text>
    </svg>
  );
}

/**
 * Enlace al inicio con el logotipo ([005] AC-1.9, FR-007), como el de `templates/base.html`: sin
 * `aria-label` (su nombre es el del logotipo, el texto visible) y sin traducir la marca. Enlace
 * común (no `Link`): la dirección puede atenderla Django o Next.js según las rutas conmutadas (R-20).
 */
export function EnlaceInicio() {
  return (
    // eslint-disable-next-line @next/next/no-html-link-for-pages
    <a
      href="/"
      translate="no"
      className="flex min-h-control items-center rounded-control text-primary no-underline"
    >
      <Logotipo className="h-8 w-auto" />
    </a>
  );
}
