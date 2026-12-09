/*
 * Estadísticas (09/12/2026): mejora sin la que la pantalla sigue funcionando (NFR-007).
 * Enter en "Número" envía con "Consultar" (no con "Aplicar", el primer botón del formulario), así se
 * vuelve a la hoja de frecuencias (#frecuencias) en lugar del principio de la página. Sin scripts,
 * "Consultar" ya lo hace con su formaction.
 */
(function () {
  document.addEventListener("keydown", function (evento) {
    var campo = evento.target;
    if (evento.key !== "Enter" || !campo || campo.id !== "est-numero") return;
    var boton = document.getElementById("est-consultar");
    if (!boton || !campo.form || typeof campo.form.requestSubmit !== "function") return;
    evento.preventDefault();
    campo.form.requestSubmit(boton);
  });
})();
