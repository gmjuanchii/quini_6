/**
 * Requisitos de la contraseña nueva (rediseño de Crear cuenta, 09/12/2026): el mismo marcado que
 * `templates/ui/_requisitos_contrasena.html`. Va debajo de "Repetir contraseña" y describe el campo
 * `id` (`aria-describedby` `‹id›_requisitos`). Un requisito cumplido se ve en verde con su tilde; si
 * la contraseña tiene error, los que faltan, en rojo con una cruz (solo CSS, `.campo--error` del
 * campo `password`). El estado se lee también como
 * texto, nunca solo por el color. Estilos en ui/cuenta.css.
 */
import { REQUISITOS, type Requisito } from "@/lib/contrasena";
import { msg } from "@/lib/mensajes";

export function RequisitosContrasena({
  id,
  estados,
}: {
  id: string;
  estados: Partial<Record<Requisito, boolean>>;
}) {
  const cumplido = msg("cuenta.requisito_cumplido");
  const pendiente = msg("cuenta.requisito_pendiente");
  return (
    <div
      className="requisitos"
      id={`${id}_requisitos`}
      data-requisitos={id}
      data-texto-cumplido={cumplido}
      data-texto-pendiente={pendiente}
    >
      <p className="requisitos__titulo">{msg("cuenta.requisitos_titulo")}</p>
      <ul className="requisitos__lista">
        {REQUISITOS.map(([nombre, clave]) => {
          const estado = Boolean(estados[nombre]);
          return (
            <li
              key={nombre}
              className="requisito"
              data-requisito={nombre}
              data-cumple={estado ? "" : undefined}
            >
              <span className="requisito__casilla" aria-hidden="true" />
              <span>
                {msg(clave)}{" "}
                <span className="visualmente-oculto" data-estado="">
                  {estado ? cumplido : pendiente}
                </span>
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

/** "Las contraseñas coinciden" bajo la contraseña repetida (vacío mientras no coinciden). */
export function Coincidencia({ original, coincide }: { original: string; coincide: boolean }) {
  const texto = msg("cuenta.contrasenas_coinciden");
  return (
    <p
      className="coincidencia"
      data-coincidencia={original}
      data-texto={texto}
      data-coincide={coincide ? "" : undefined}
      aria-live="polite"
    >
      {coincide ? texto : ""}
    </p>
  );
}
