/**
 * Resumen informativo del período (rediseño de Estadísticas, 08/12/2026; corregido el 09/12/2026):
 * el mismo marcado que `templates/estadisticas/_premios.html`. Componente de servidor con los datos de
 * `GET /api/v1/estadisticas/` (`premios` y `numeros`). Jerarquía: los dos importes mandan; debajo, los
 * conteos con la tira de casilleros (un casillero por sorteo, vacío si el pozo mayor quedó vacante);
 * después, el premio individual más alto y el promedio; al final, los 6 números con más apariciones
 * (enlaces que los consultan, con su globo).
 */
import type { components } from "@/api/esquema";
import { cantidad, dosDigitos, fecha, pesos, porcentaje } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";

type Premios = components["schemas"]["PremiosPeriodoEst"];
type Frecuencia = components["schemas"]["FrecuenciaNumero"];

/**
 * Los `cantidad` números con más apariciones: empates por número ascendente y sin los que no salieron
 * (como `mas_frecuentes` de `dominio/estadisticas.py`). Solo describe el período (RN-47).
 */
export function masFrecuentes(numeros: Frecuencia[], cantidadNumeros = 6): Frecuencia[] {
  return numeros
    .filter((f) => f.frecuencia > 0)
    .sort((a, b) => b.frecuencia - a.frecuencia || a.numero - b.numero)
    .slice(0, cantidadNumeros);
}

export function PremiosPeriodo({
  premios,
  modalidad,
  numeros,
  hrefNumero,
}: {
  premios: Premios;
  modalidad: string;
  numeros: Frecuencia[];
  hrefNumero: (numero: number) => string;
}) {
  const sinGanadores = (
    <dd>
      <span className="est-destacado__procedencia">{msg("est.premios_sin_ganadores")}</span>
    </dd>
  );
  const mas = masFrecuentes(numeros);
  return (
    <section className="est-hoja est-premios" aria-labelledby="titulo-premios">
      <div className="est-hoja__cabeza">
        <h2 id="titulo-premios" className="est-modalidad">
          {msg("est.premios_titulo", { modalidad })}
        </h2>
        <p className="est-dato">
          {msg("rot.est_premios_periodo", {
            desde: fecha(premios.primera_fecha),
            hasta: fecha(premios.ultima_fecha),
          })}
        </p>
      </div>

      <dl className="est-importes">
        <div className="est-importe">
          <dt>{msg("est.premios_destinado")}</dt>
          <dd>{pesos(premios.destinado)}</dd>
        </div>
        <div className="est-importe">
          <dt>{msg("est.premios_repartido")}</dt>
          <dd>{pesos(premios.repartido)}</dd>
        </div>
      </dl>

      <dl className="est-conteos">
        <div>
          <dt>{msg("est.premios_sorteos")}</dt>
          <dd>{cantidad(premios.cantidad_sorteos)}</dd>
        </div>
        <div>
          <dt>{msg("est.premios_ganadores")}</dt>
          <dd>{cantidad(premios.ganadores)}</dd>
        </div>
        <div className="est-conteos__vacantes">
          <dt>{msg("est.premios_vacantes")}</dt>
          <dd>
            <span>{cantidad(premios.sorteos_vacantes)}</span>
            <span className="est-casilleros" aria-hidden="true">
              {premios.sorteos.map((s) => (
                <span
                  key={s.sorteo}
                  className={s.vacante ? "est-casillero est-casillero--vacante" : "est-casillero"}
                  title={msg(s.vacante ? "rot.est_casillero_vacante" : "rot.est_casillero_ganado", {
                    sorteo: s.sorteo,
                    fecha: fecha(s.fecha),
                  })}
                />
              ))}
            </span>
            <span className="est-casilleros__nota" aria-hidden="true">
              {msg("est.premios_casilleros")}
            </span>
          </dd>
        </div>
      </dl>

      <dl className="est-destacados">
        <div>
          <dt>{msg("est.premios_maximo")}</dt>
          {premios.maximo ? (
            <dd>
              <span className="est-destacado__importe">{pesos(premios.maximo.importe)}</span>{" "}
              <span className="est-destacado__procedencia">
                {msg("est.premios_procedencia", {
                  categoria: premios.maximo.categoria,
                  sorteo: premios.maximo.sorteo,
                  fecha: fecha(premios.maximo.fecha),
                })}
              </span>
            </dd>
          ) : (
            sinGanadores
          )}
        </div>
        <div>
          <dt>{msg("est.premios_promedio")}</dt>
          {premios.promedio ? (
            <dd>
              <span className="est-destacado__importe">{pesos(premios.promedio)}</span>{" "}
              <span className="est-destacado__procedencia">
                {msg("est.premios_promedio_ayuda")}
              </span>
            </dd>
          ) : (
            sinGanadores
          )}
        </div>
      </dl>

      {mas.length > 0 && (
        /* Cada bolilla consulta su número; el globo (CSS, sin scripts) aparece al pasar o con el foco. */
        <div className="est-mas-frecuentes">
          <h3 id="titulo-mas-frecuentes" className="est-mas-frecuentes__titulo">
            {msg("est.premios_mas_frecuentes")}
          </h3>
          <ol className="est-mas-frecuentes__lista" aria-labelledby="titulo-mas-frecuentes">
            {mas.map((f) => (
              <li key={f.numero}>
                <a href={hrefNumero(f.numero)} className="est-mas-frecuentes__numero">
                  <span aria-hidden="true">{dosDigitos(f.numero)}</span>
                  <span className="est-globo">
                    {msgCantidad("rot.est_mas_frecuente", f.frecuencia, {
                      numero: dosDigitos(f.numero),
                      frecuencia: f.frecuencia,
                      porcentaje: porcentaje(f.porcentaje),
                    })}
                  </span>
                </a>
              </li>
            ))}
          </ol>
        </div>
      )}
      <p className="est-nota">{msg("est.premios_nota")}</p>
    </section>
  );
}
