/* Simulación: casilleros de la combinación (mejora progresiva; 16/12/2026, a pedido del
   responsable). Sin scripts, el formulario funciona igual y el servidor valida todo.
   - Foco inicial en "Número 1" con la página vacía (data-foco-inicial), solo con un puntero fino:
     en el teléfono no se abre el teclado sin que se pida (ui/patrones.md § 5.6).
   - Al completar un número pasa al casillero siguiente: con dos cifras, o con una de 5 a 9
     (ningún número de 50 en adelante es válido). Con el casillero vacío, la tecla de borrar vuelve
     al anterior.
   Mismo comportamiento que frontend/src/app/simulacion/_componentes/casilleros.ts. */
(function () {
  "use strict";

  var form = document.querySelector("form[data-formulario-simulacion]");
  if (!form) { return; }

  var casilleros = ["n1", "n2", "n3", "n4", "n5", "n6"].map(function (n) {
    return form.querySelector('input[name="' + n + '"]');
  });

  function completo(valor) { return /^\d{2}$/.test(valor) || /^[5-9]$/.test(valor); }

  if (form.hasAttribute("data-foco-inicial") && casilleros[0] &&
      window.matchMedia("(pointer: fine)").matches &&
      (!document.activeElement || document.activeElement === document.body)) {
    casilleros[0].focus();
  }

  form.addEventListener("input", function (evento) {
    var i = casilleros.indexOf(evento.target);
    var escribe = !evento.inputType || evento.inputType.indexOf("insert") === 0;  // no al borrar
    if (i < 0 || i === casilleros.length - 1 || !escribe || !completo(evento.target.value)) {
      return;
    }
    casilleros[i + 1].focus();
    casilleros[i + 1].select();
  });

  form.addEventListener("keydown", function (evento) {
    var i = casilleros.indexOf(evento.target);
    if (i > 0 && evento.key === "Backspace" && evento.target.value === "") {
      evento.preventDefault();
      casilleros[i - 1].focus();
    }
  });
})();
