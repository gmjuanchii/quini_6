/* Resultados (prototipo/interface-design): "Mis 6 números" y el calendario de la búsqueda.
   "Mis 6 números" solo pinta las coincidencias en esta página: no guarda ni envía nada, y no calcula
   aciertos ni premios (eso es de Mis jugadas, en el servidor). Los textos vienen del catálogo. */
(function () {
  "use strict";

  var boleta = document.getElementById("boleta");
  if (boleta) {
    var campos = Array.from(boleta.querySelectorAll("input"));
    var salidos = Array.from(document.querySelectorAll(".jugada [data-n]"));
    var ayuda = document.getElementById("ayuda-boleta");
    var borrar = boleta.querySelector('[type="reset"]');
    var textos = boleta.dataset;

    var pintar = function () {
      var vistos = new Set();
      var error = "";
      campos.forEach(function (campo) {
        var nn = campo.value;
        var motivo = "";
        if (nn.length === 2) {
          if (Number(nn) > 45) { motivo = textos.msgRango; }
          else if (vistos.has(nn)) { motivo = textos.msgRepetido.replace("{nn}", nn); }
          else { vistos.add(nn); }
        }
        error = error || motivo;
        campo.setAttribute("aria-invalid", motivo ? "true" : "false");
        campo.classList.toggle("sale", nn.length === 2 && !motivo);
      });
      salidos.forEach(function (li) { li.classList.toggle("sale", vistos.has(li.dataset.n)); });
      var escritos = campos.some(function (campo) { return campo.value; });
      boleta.classList.toggle("con-numeros", escritos);
      boleta.classList.toggle("con-error", Boolean(error));
      borrar.hidden = !escritos;
      ayuda.textContent = error || (escritos ? "" : textos.msgAyuda);
    };

    campos.forEach(function (campo, i) {
      campo.addEventListener("focus", function () { campo.select(); });
      campo.addEventListener("input", function () {
        campo.value = campo.value.replace(/\D/g, "");
        pintar();
        if (campo.value.length === 2 && campo.getAttribute("aria-invalid") === "false" && campos[i + 1]) {
          campos[i + 1].focus();
        }
      });
      campo.addEventListener("blur", function () {
        if (campo.value.length === 1) { campo.value = "0" + campo.value; pintar(); }
      });
      campo.addEventListener("keydown", function (e) {
        if (e.key === "Backspace" && !campo.value && i) { e.preventDefault(); campos[i - 1].focus(); }
      });
      campo.addEventListener("paste", function (e) {
        var numeros = e.clipboardData.getData("text").match(/\d{1,2}/g) || [];
        if (numeros.length < 2) { return; }
        e.preventDefault();
        numeros.slice(0, campos.length - i).forEach(function (n, j) { campos[i + j].value = n.padStart(2, "0"); });
        pintar();
      });
    });
    boleta.addEventListener("reset", function () {
      setTimeout(function () { pintar(); campos[0].focus(); });
    });
    pintar(); // el navegador puede conservar lo escrito al volver a la página
  }

  var buscar = document.getElementById("buscar-sorteo");
  var fecha = document.getElementById("fecha-sorteo");
  if (buscar && fecha) {
    document.getElementById("elegir-fecha").addEventListener("click", function () { fecha.showPicker(); });
    fecha.addEventListener("change", function () {
      buscar.value = fecha.value.split("-").reverse().join("/");
      buscar.dispatchEvent(new Event("input", { bubbles: true }));
    });
  }

  // "Mostrar más sorteos" desaparece al usarlo: el foco sigue en el primer sorteo agregado.
  document.addEventListener("htmx:beforeSwap", function (e) {
    if (!e.detail.target.classList.contains("mostrar-mas")) { return; }
    var mostrados = document.querySelectorAll(".sorteo").length;
    document.addEventListener("htmx:afterSettle", function () {
      var nuevo = document.querySelectorAll(".sorteo summary")[mostrados];
      if (nuevo) { nuevo.focus(); }
    }, { once: true });
  });
})();
