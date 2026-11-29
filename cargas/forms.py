"""[004] FR-006, FR-016, AC-1.11: formulario de subida de archivos (T045).

El campo ``archivos`` acepta varios archivos a la vez; los límites de tamaño y cantidad los
verifica ``dominio.carga.limites.verificar_lote`` con los textos del catálogo.
"""

from django import forms

from dominio.carga.limites import verificar_lote
from dominio.mensajes import mensaje


class SelectorArchivos(forms.FileInput):
    """``<input type="file" name="archivos" multiple accept=".csv,text/csv">``."""

    allow_multiple_selected = True

    def __init__(self, attrs=None):
        super().__init__({"accept": ".csv,text/csv", "multiple": True, **(attrs or {})})


class CampoArchivos(forms.FileField):
    widget = SelectorArchivos

    def clean(self, data, initial=None):
        archivos = data if isinstance(data, list | tuple) else ([data] if data else [])
        if not archivos:
            raise forms.ValidationError(self.error_messages["required"], code="required")
        return [super(CampoArchivos, self).clean(archivo, initial) for archivo in archivos]


class SubirArchivosForm(forms.Form):
    archivos = CampoArchivos(
        label=mensaje("carga.archivos"),
        help_text=mensaje("carga.archivos_ayuda"),
        error_messages={"required": mensaje("carga.falta_archivo")},
    )

    def clean_archivos(self):
        archivos = self.cleaned_data["archivos"]
        error = verificar_lote([(a.name, a.size) for a in archivos])
        if error is not None:
            raise forms.ValidationError(error.texto, code=error.clave)
        return archivos
