/* [005] AC-4.7, FR-028, R-23: aviso de cambios sin guardar en los formularios con
   data-aviso-cambios (Números, Premios, Cargar a mano, Modificar sorteo, Registrar/Editar jugada).
   Con el primer cambio, el navegador pide confirmar antes de cerrar o recargar (beforeunload, con su
   propio texto); enviar el formulario o pulsar "Cancelar" (data-cancelar) no avisan. Sin scripts no
   existe. Equivalente de AvisoCambios (frontend/src/components/aviso-cambios.tsx). */
(function () {
  var modificado = false;
  var formularios = document.querySelectorAll("form[data-aviso-cambios]");
  if (!formularios.length) return;
  formularios.forEach(function (formulario) {
    formulario.addEventListener("input", function () { modificado = true; });
    formulario.addEventListener("submit", function () { modificado = false; });
  });
  document.addEventListener("click", function (evento) {
    if (evento.target.closest && evento.target.closest("[data-cancelar]")) modificado = false;
  }, true);
  window.addEventListener("beforeunload", function (evento) {
    if (!modificado) return;
    evento.preventDefault();
    evento.returnValue = "";
  });
})();
