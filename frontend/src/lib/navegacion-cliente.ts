/**
 * Escucha único de clics del documento para la navegación del cliente ([005] AC-2.8, AC-4.7, R-23;
 * react-best-practices `client-event-listeners`). Se instala una sola vez, en fase de captura (antes
 * que el `Link` de Next.js): ante un clic primario sin teclas modificadoras en un `<a>` del mismo
 * origen, sin `target` ni `download`, que cambia algo más que el fragmento, primero consulta las
 * guardas (`AvisoCambios`: si alguna devuelve `false`, la navegación se cancela) y, si sigue, avisa
 * a los que esperan una navegación (`IndicadorNavegacion`).
 */
/** Recibe el clic; devuelve `false` para quedarse en la página. */
type Guarda = (evento: MouseEvent) => boolean;
type Aviso = () => void;

const guardas = new Set<Guarda>();
const avisos = new Set<Aviso>();
let instalado = false;

/** El destino de un clic que navega dentro de la aplicación, o `null` si no corresponde. */
export function destinoInterno(evento: MouseEvent): URL | null {
  if (evento.defaultPrevented || evento.button !== 0) return null;
  if (evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return null;
  const enlace = (evento.target as Element | null)?.closest?.("a");
  if (!enlace || !enlace.getAttribute("href")) return null;
  if ((enlace.target && enlace.target !== "_self") || enlace.hasAttribute("download")) return null;
  const destino = new URL(enlace.href, window.location.href);
  if (destino.origin !== window.location.origin) return null;
  const actual = new URL(window.location.href);
  if (destino.pathname === actual.pathname && destino.search === actual.search) return null;
  return destino;
}

function alHacerClic(evento: MouseEvent) {
  if (!destinoInterno(evento)) return;
  for (const guarda of guardas) {
    if (!guarda(evento)) {
      evento.preventDefault();
      evento.stopPropagation();
      return;
    }
  }
  for (const aviso of avisos) aviso();
}

function instalar() {
  if (instalado || typeof document === "undefined") return;
  document.addEventListener("click", alHacerClic, true);
  instalado = true;
}

/** Una guarda que decide si se puede salir (devuelve `false` para quedarse). */
export function registrarGuarda(guarda: Guarda): () => void {
  instalar();
  guardas.add(guarda);
  return () => guardas.delete(guarda);
}

/** Avisa cada vez que empieza una navegación del cliente que nadie canceló. */
export function alEmpezarNavegacion(aviso: Aviso): () => void {
  instalar();
  avisos.add(aviso);
  return () => avisos.delete(aviso);
}

/** Solo para pruebas: quita el escucha y las suscripciones. */
export function reiniciarParaPruebas() {
  if (instalado) document.removeEventListener("click", alHacerClic, true);
  instalado = false;
  guardas.clear();
  avisos.clear();
}
