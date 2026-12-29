"""Formulario de jugada (R-10). El servidor valida todo con ``dominio/``; el selector de
JavaScript es solo una mejora progresiva."""

from django import forms

from dominio.mensajes import MENSAJES, mensaje
from dominio.modalidades import error_modalidades
from dominio.numeros import mensaje_error, validar_jugada
from dominio.tipos import ORDEN_MODALIDADES, Modalidad
from jugadas import servicios

ELEGI_CONCURSO = MENSAJES["jugada.elegi_concurso"]
OPCIONES_NUMEROS = [(f"{n:02d}", f"{n:02d}") for n in range(46)]


class SelectConcurso(forms.Select):
    """Agrega a cada opción las modalidades del concurso (slugs): con scripts, el formulario solo
    ofrece esas (AC-4.6)."""

    def __init__(self, *args, modalidades_por_numero=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.modalidades_por_numero = modalidades_por_numero or {}

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        opcion = super().create_option(name, value, label, selected, index, subindex, attrs)
        modalidades = self.modalidades_por_numero.get(str(value))
        if modalidades:
            opcion["attrs"]["data-modalidades"] = " ".join(modalidades)
        return opcion


class NumerosLibres(forms.MultipleChoiceField):
    """Acepta cualquier valor: la validación de rango y repetidos la hace el dominio."""

    def valid_value(self, value):
        return True


class JugadaForm(forms.Form):
    concurso = forms.CharField(label=MENSAJES["jugada.campo_sorteo"], required=False)
    modalidades = forms.MultipleChoiceField(
        label=MENSAJES["jugada.campo_modalidades"],
        choices=[(m.slug, m.nombre) for m in ORDEN_MODALIDADES],
        required=False,
        widget=forms.CheckboxSelectMultiple,
        error_messages={"invalid_choice": MENSAJES["api.dato_invalido"]},
    )
    numeros = NumerosLibres(
        label=MENSAJES["jugada.elegir_numeros"],
        choices=OPCIONES_NUMEROS,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    confirmar_duplicado = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, concurso_actual=None, **kwargs):
        super().__init__(*args, **kwargs)
        disponibles = list(servicios.concursos_disponibles())
        if concurso_actual is not None and concurso_actual.pk not in {c.pk for c in disponibles}:
            disponibles.insert(0, concurso_actual)
        self.concurso_actual = concurso_actual
        self.fields["concurso"].widget = SelectConcurso(
            choices=[("", MENSAJES["jugada.opcion_sorteo"])]
            + [
                (str(c.numero), f"Sorteo N.º {c.numero} — {c.fecha_sorteo:%d/%m/%Y}")
                for c in disponibles
            ],
            modalidades_por_numero={
                str(c.numero): [mc.modalidad_enum.slug for mc in _ordenadas(c)] for c in disponibles
            },
        )

    def clean_concurso(self):
        valor = (self.cleaned_data.get("concurso") or "").strip()
        if not valor:
            raise forms.ValidationError(ELEGI_CONCURSO)
        resultado = servicios.resolver_concurso(valor, self.concurso_actual)
        if isinstance(resultado, servicios.ErrorJugada):
            raise forms.ValidationError(resultado.mensaje)
        return resultado

    def _limpiar_modalidades(self, datos) -> None:
        """RN-05: una o varias de las aplicables al concurso elegido."""
        if "modalidades" not in datos:  # ya tiene un error de valor desconocido
            return
        elegidas = frozenset(Modalidad.desde_slug(s) for s in datos["modalidades"])
        concurso = datos.get("concurso")
        aplicables = (
            None if concurso is None else {mc.modalidad_enum for mc in concurso.modalidades.all()}
        )
        error = error_modalidades(elegidas, aplicables)
        if error is not None:
            clave, variables = error
            self.add_error("modalidades", mensaje(clave, **variables))
        else:
            datos["modalidades"] = elegidas

    def clean(self):
        datos = super().clean()
        self._limpiar_modalidades(datos)
        resultado = validar_jugada(list(self.data.getlist(self.add_prefix("numeros"))))
        if isinstance(resultado, list):
            for error in resultado:
                self.add_error("numeros", mensaje_error(error))
        else:
            datos["numeros_validos"] = resultado
        datos["confirmar_duplicado"] = datos.get("confirmar_duplicado") == "1"
        return datos


def _ordenadas(concurso):
    orden = {m.value: i for i, m in enumerate(ORDEN_MODALIDADES)}
    return sorted(concurso.modalidades.all(), key=lambda mc: orden[mc.modalidad])
