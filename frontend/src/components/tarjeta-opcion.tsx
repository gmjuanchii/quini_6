/**
 * TarjetaOpcion ([004] FR-001, AC-3.1, contracts/componentes.md § 1): componente de servidor con el
 * mismo marcado que `templates/ui/_tarjeta_opcion.html`. Toda la tarjeta es un enlace con `<h2>`
 * (título = nombre accesible) y `<p>` (descripción, por `aria-describedby`).
 */
import Link from "next/link";

export type Opcion = { clave: string; titulo: string; descripcion: string; href: string };

export function TarjetaOpcion({ opcion }: { opcion: Opcion }) {
  const ayuda = `opcion-${opcion.clave}-ayuda`;
  const titulo = `opcion-${opcion.clave}-titulo`;
  return (
    <Link
      href={opcion.href}
      className="tarjeta-opcion flex h-full flex-col gap-2 rounded-card border border-border bg-surface p-5 text-foreground no-underline shadow-1 hover:border-primary hover:shadow-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
      aria-labelledby={titulo}
      aria-describedby={ayuda}
      data-tarjeta-opcion={opcion.clave}
    >
      <h2 id={titulo} className="m-0 text-xl font-semibold text-primary">{opcion.titulo}</h2>
      <p id={ayuda} className="m-0 text-muted-foreground">
        {opcion.descripcion}
      </p>
    </Link>
  );
}
