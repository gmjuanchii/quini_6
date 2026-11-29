/* [004] SelectorArchivos (AC-1.1, AC-1.11, contracts/componentes.md § 1): mejora progresiva.
   Sin scripts, el control nativo del navegador y el servidor valida los límites (R-13). Con
   scripts: lista "Archivos elegidos" (nombre y tamaño) en una región aria-live y validación previa
   de los límites con los textos del catálogo que el servidor escribe en data-msg-*. No sube nada. */
(function () {
  "use strict";

  var tamano = new Intl.NumberFormat("es-AR", {
    style: "unit",
    unit: "kilobyte",
    maximumFractionDigits: 1,
  });

  function iniciar(raiz) {
    var campo = raiz.querySelector('input[type="file"][name="archivos"]');
    if (!campo) return;
    var titulo = raiz.querySelector("[data-titulo-elegidos]");
    var lista = raiz.querySelector("[data-lista-elegidos]");
    var error = document.getElementById(campo.id + "_error");
    var textoError = error && error.querySelector("[data-texto-error]");
    var maxArchivos = Number(raiz.dataset.maxArchivos);
    var maxArchivo = Number(raiz.dataset.maxBytesArchivo);
    var maxLote = Number(raiz.dataset.maxBytesLote);

    function problema() {
      var archivos = Array.prototype.slice.call(campo.files || []);
      var total = archivos.reduce(function (suma, a) { return suma + a.size; }, 0);
      if (archivos.length > maxArchivos || total > maxLote) return raiz.dataset.msgLote;
      for (var i = 0; i < archivos.length; i++) {
        if (archivos[i].size > maxArchivo) {
          return raiz.dataset.msgArchivo.replace("{nombre}", archivos[i].name);
        }
      }
      return "";
    }

    function describir(conError) {
      var ids = (campo.getAttribute("aria-describedby") || "").split(/\s+/).filter(function (id) {
        return id && id !== campo.id + "_error";
      });
      if (conError && error) ids.push(error.id);
      if (ids.length) campo.setAttribute("aria-describedby", ids.join(" "));
      else campo.removeAttribute("aria-describedby");
    }

    function mostrar(texto) {
      if (!error || !textoError) return;
      textoError.textContent = texto;
      error.hidden = !texto;
      if (texto) campo.setAttribute("aria-invalid", "true");
      else campo.removeAttribute("aria-invalid");
      describir(Boolean(texto));
    }

    function listar() {
      var archivos = Array.prototype.slice.call(campo.files || []);
      lista.textContent = "";
      archivos.forEach(function (archivo) {
        var item = document.createElement("li");
        item.textContent = archivo.name + " (" + tamano.format(archivo.size / 1024) + ")";
        lista.appendChild(item);
      });
      titulo.hidden = archivos.length === 0;
    }

    campo.addEventListener("change", function () {
      listar();
      mostrar(problema());
    });

    if (campo.form) {
      campo.form.addEventListener(
        "submit",
        function (evento) {
          var texto = problema();
          if (texto) {
            evento.preventDefault();
            evento.stopImmediatePropagation();
            mostrar(texto);
            campo.focus();
          }
        },
        true
      );
    }
  }

  document.querySelectorAll("[data-selector-archivos]").forEach(iniciar);
})();
