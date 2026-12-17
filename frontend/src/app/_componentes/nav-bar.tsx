/**
 * NavBar ([003] contracts/componentes.md; AC-5.1 a AC-5.5, AC-5.7, FR-014 a FR-018, AC-14.1): el
 * mismo encabezado que `templates/base.html` (textos, iconos, variantes y orden), con la sección
 * activa marcada con `aria-current="page"`. Las secciones dependen del perfil que informa Django.
 */
import { EnlaceInicio } from "@/components/marca";
import { boton } from "@/components/ui/variantes";
import type { ClaveMensaje } from "@/lib/mensajes";
import { msg } from "@/lib/mensajes";
import type { Sesion } from "@/lib/sesion";
import type { Tema } from "@/lib/tema";

import { AccountMenu } from "./account-menu";
import { MenuAjustes } from "./menu-ajustes";
import { NavegacionMovil } from "./navegacion-movil";

type Seccion = { href: string; clave: ClaveMensaje; activa: (ruta: string) => boolean };

const empiezaCon = (prefijo: string) => (ruta: string) => ruta.startsWith(prefijo);

const PUBLICAS: Seccion[] = [
  {
    href: "/resultados/",
    clave: "nav.resultados",
    activa: (r) => r === "/" || r.startsWith("/resultados/"),
  },
  { href: "/estadisticas/", clave: "nav.estadisticas", activa: empiezaCon("/estadisticas/") },
  // [006] R-08, T023 (ui/patrones.md § 4.2): para todos los perfiles, antes de "Mis jugadas".
  { href: "/simulacion/", clave: "nav.simulacion", activa: empiezaCon("/simulacion/") },
];
const REGISTRADAS: Seccion[] = [
  { href: "/mis-jugadas/", clave: "nav.mis_jugadas", activa: empiezaCon("/mis-jugadas/") },
];
const ADMINISTRACION: Seccion[] = [
  {
    href: "/administracion/", // [004] FR-001: la entrada de Administración
    clave: "nav.administracion",
    activa: empiezaCon("/administracion/"),
  },
];

/** Mismas clases que `clase_enlace` de templates/base.html. */
export const CLASE_ENLACE =
  "flex min-h-control min-w-control items-center rounded-full border border-transparent px-3 font-medium whitespace-nowrap text-foreground no-underline transition-colors hover:bg-muted active:bg-border aria-[current=page]:border-border-input aria-[current=page]:bg-muted";

export function NavBar({ sesion, ruta, tema }: { sesion: Sesion; ruta: string; tema: Tema }) {
  const secciones = [
    ...PUBLICAS,
    ...(sesion.correo ? REGISTRADAS : []),
    ...(sesion.correo && sesion.es_administrador ? ADMINISTRACION : []),
  ];
  const rutaSinConsulta = ruta.split("?")[0] ?? "/";

  return (
    <header className="encabezado-q border-b border-border bg-background">
      <NavegacionMovil
        logotipo={<EnlaceInicio />}
        textoMenu={msg("nav.menu")}
        etiquetaNavegacion={msg("nav.principal")}
        ajustes={<MenuAjustes tema={tema} ruta={ruta} />}
      >
        <ul
          data-secciones=""
          className="flex flex-col gap-1 py-2 lg:flex-row lg:flex-wrap lg:py-0"
          role="list"
        >
          {secciones.map((s) => (
            <li key={s.href}>
              <a
                href={s.href}
                className={CLASE_ENLACE}
                aria-current={s.activa(rutaSinConsulta) ? "page" : undefined}
              >
                {msg(s.clave)}
              </a>
            </li>
          ))}
        </ul>
        <div className="flex flex-col gap-2 border-t border-border py-2 lg:ml-auto lg:flex-row lg:items-center lg:border-0 lg:py-0">
          {sesion.correo ? (
            <AccountMenu correo={sesion.correo} />
          ) : (
            <>
              <a
                data-variante="fantasma"
                href="/ingresar/"
                className={boton({ variante: "fantasma" })}
              >
                <span>{msg("nav.ingresar")}</span>
              </a>
              <a
                data-variante="principal"
                href="/registrarse/"
                className={boton({ variante: "principal" })}
              >
                <span>{msg("nav.crear_cuenta")}</span>
              </a>
            </>
          )}
        </div>
      </NavegacionMovil>
    </header>
  );
}
