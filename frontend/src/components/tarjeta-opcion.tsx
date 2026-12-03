/**
 * TarjetaOpcion ([004] FR-001, AC-3.1, contracts/componentes.md § 1; [005] ui/patrones.md § 5.4):
 * componente de servidor con el mismo marcado que `templates/ui/_tarjeta_opcion.html`. El título es
 * el enlace (nombre accesible = texto visible, FR-007) y cubre toda la tarjeta con un
 * pseudo-elemento; la descripción va por `aria-describedby`. [005] HU-11, T154: el dato de estado
 * que entrega la API (sin color de estado); cada cantidad con enlace queda por encima del enlace de
 * la tarjeta, con su propio nombre accesible.
 */
import Link from "next/link";
import { Fragment } from "react";

type Parte = {
  cantidad: number;
  texto: string;
  href?: string | null;
  nombre_accesible?: string | null;
};
export type Opcion = {
  clave: string;
  titulo: string;
  descripcion: string;
  href: string;
  estado?: {
    sin_pendientes: boolean;
    texto_sin_pendientes?: string | null;
    partes: Parte[];
  } | null;
};

export function TarjetaOpcion({ opcion }: { opcion: Opcion }) {
  const ayuda = `opcion-${opcion.clave}-ayuda`;
  const titulo = `opcion-${opcion.clave}-titulo`;
  return (
    <div
      className="tarjeta-opcion relative flex h-full w-full flex-col gap-2 rounded-card border border-border bg-surface p-5 text-foreground hover:border-primary"
      data-tarjeta-opcion={opcion.clave}
    >
      <h2 id={titulo} className="m-0 text-lg">
        <Link
          href={opcion.href}
          className="tarjeta-opcion__enlace text-primary no-underline"
          aria-describedby={ayuda}
        >
          {opcion.titulo}
        </Link>
      </h2>
      <p id={ayuda} className="m-0 text-muted-foreground">
        {opcion.descripcion}
      </p>
      {opcion.estado ? (
        <p className="m-0 text-sm text-muted-foreground" data-dato-estado={opcion.clave}>
          {opcion.estado.sin_pendientes
            ? opcion.estado.texto_sin_pendientes
            : opcion.estado.partes.map((parte, i) => (
                <Fragment key={parte.texto}>
                  {i > 0 ? (
                    <>
                      {" "}
                      <span aria-hidden="true">·</span>{" "}
                    </>
                  ) : null}
                  {parte.href ? (
                    <Link
                      href={parte.href}
                      className="relative z-10 text-primary underline-offset-2 hover:underline"
                      aria-label={parte.nombre_accesible ?? undefined}
                    >
                      {parte.texto}
                    </Link>
                  ) : (
                    <span>{parte.texto}</span>
                  )}
                </Fragment>
              ))}
        </p>
      ) : null}
    </div>
  );
}
