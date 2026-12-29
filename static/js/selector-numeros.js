/* Formulario de jugada (números y modalidades): mejora progresiva (R-10).
   Sin JavaScript, el formulario funciona igual con las casillas; el servidor repite todas
   las validaciones (AC-4.2 a AC-4.6).
   [003] R-13, HU-11: los textos salen del catálogo; el servidor los escribe en data-msg-* del
   selector (#selector-numeros) y aquí solo se completan sus variables ({n}).
   [001] RN-05 (enmienda del 22/12/2026): solo se ofrecen las modalidades del sorteo elegido. */
(function () {
  "use strict";

  var form = document.getElementById("form-jugada");
  if (!form) { return; }

  var casillas = Array.prototype.slice.call(form.querySelectorAll('input[name="numeros"]'));
  var contador = document.getElementById("contador-numeros");
  var mensaje = document.getElementById("mensaje-selector");
  var concurso = form.querySelector('select[name="concurso"]');
  var modalidades = Array.prototype.slice.call(form.querySelectorAll('input[name="modalidades"]'));
  var MAXIMO = 6;
  var selector = document.getElementById("selector-numeros");
  var textos = (selector && selector.dataset) || {};

  function texto(nombre, valores) {
    return (textos[nombre] || "").replace(/\{(\w+)\}/g, function (_, clave) {
      return valores && valores[clave] !== undefined ? valores[clave] : "{" + clave + "}";
    });
  }

  function marcadas() { return casillas.filter(function (c) { return c.checked; }); }
  function avisar(texto) { mensaje.textContent = texto || ""; }

  function actualizarContador() {
    var faltan = MAXIMO - marcadas().length;
    // [005] AC-1.4: "Falta 1 número" (jugada.faltan_uno) con un solo número por elegir.
    var clave = faltan === 1 && textos.msgFaltanUno ? "msgFaltanUno" : "msgFaltan";
    contador.textContent = faltan > 0 ? texto(clave, { n: faltan }) : texto("msgCompletos");
  }

  casillas.forEach(function (casilla) {
    casilla.addEventListener("change", function () {
      if (casilla.checked && marcadas().length > MAXIMO) {
        casilla.checked = false;
        avisar(texto("msgExactamenteSeis"));
      } else {
        avisar("");
      }
      actualizarContador();
    });
  });

  /* Una casilla oculta queda deshabilitada: no se envía. Sin sorteo elegido se ven todas. */
  function mostrarModalidades() {
    var opcion = concurso.options[concurso.selectedIndex];
    var aplicables = opcion && opcion.getAttribute("data-modalidades");
    modalidades.forEach(function (casilla) {
      var visible = !aplicables || aplicables.split(" ").indexOf(casilla.value) !== -1;
      casilla.disabled = !visible;
      casilla.closest("label").hidden = !visible;
    });
  }

  if (concurso) {
    concurso.addEventListener("change", mostrarModalidades);
    mostrarModalidades();
  }

  if (mensaje) { mensaje.setAttribute("role", "status"); }
  actualizarContador();
})();
