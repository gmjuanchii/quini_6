/**
 * "Resumen" de la simulación ([006] HU-01, T024; ui/patrones.md § 5.6): sección con `ListaDatos`:
 * la combinación ordenada en bolillas (texto accesible "03, 07, …"), el período, los sorteos
 * considerados y los premios (total y, debajo, uno por modalidad). Componente de servidor: solo
 * presenta lo que responde `GET /api/v1/simulacion/`; mismo marcado que
 * `templates/simulaciones/index.html`. [006] T033: con pendientes de determinación, la línea
 * `sim.pendientes` al pie de la sección (RN-13).
 */
import type { components } from "@/api/esquema";
import { ListaDatos, type Dato } from "@/components/lista-datos";
import { cantidad, dosDigitos, fecha } from "@/lib/formato";
import { msg, msgCantidad } from "@/lib/mensajes";

type Resumen = components["schemas"]["ResumenSimulacion"];

export function ResumenSimulacion({
  combinacion,
  resumen,
}: {
  /** La combinación ordenada de menor a mayor (`consulta.combinacion`). */
  combinacion: number[];
  resumen: Resumen;
}) {
  const bolillas = combinacion.map(dosDigitos);
  const datos: Dato[] = [
    {
      rotulo: msg("sim.dato_combinacion"),
      valor: (
        <>
          <span className="visualmente-oculto">{bolillas.join(", ")}</span>
          <ul className="numeros m-0" aria-hidden="true">
            {bolillas.map((n) => (
              <li key={n} className="bolilla">
                {n}
              </li>
            ))}
          </ul>
        </>
      ),
    },
    ...(resumen.periodo_desde && resumen.periodo_hasta
      ? [
          {
            rotulo: msg("sim.dato_periodo"),
            valor: msg("sim.periodo_del_al", {
              desde: fecha(resumen.periodo_desde),
              hasta: fecha(resumen.periodo_hasta),
            }),
          },
        ]
      : []),
    {
      rotulo: msg("sim.dato_sorteos"),
      valor: <span className="cifras">{cantidad(resumen.sorteos_considerados)}</span>,
    },
    {
      rotulo: msg("sim.dato_premios"),
      valor: (
        <>
          <span className="cifras">{cantidad(resumen.total_premios)}</span>
          {resumen.premios_por_modalidad.length > 0 ? (
            <>
              {/* Separa el total de las líneas también en el texto (lectores, textContent). */}{" "}
              <ul className="sim-modalidades" data-premios-modalidad="">
                {resumen.premios_por_modalidad.map((m) => (
                  <li key={m.modalidad} translate="no">
                    {msg("sim.premios_modalidad", { modalidad: m.modalidad_nombre, n: m.cantidad })}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </>
      ),
    },
  ];
  return (
    <section
      className="seccion-detalle sim-hoja sim-resumen"
      aria-labelledby="resumen"
      data-seccion=""
    >
      <h2 id="resumen" className="sim-rotulo">
        {msg("sim.resumen")}
      </h2>
      <ListaDatos datos={datos} />
      {/* [006] RN-13, AC-2.12 (T033): solo con pendientes; texto común, sin insignia ni alerta. */}
      {resumen.pendientes_determinacion > 0 ? (
        <p className="sim-nota" data-pendientes-determinacion="">
          {msgCantidad("sim.pendientes", resumen.pendientes_determinacion, {
            n: cantidad(resumen.pendientes_determinacion),
          })}
        </p>
      ) : null}
    </section>
  );
}
