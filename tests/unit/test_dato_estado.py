"""[005] HU-11 (T145): el dato de estado de las opciones de Administración (data-model.md § 2).

AC-11.1: "3 listos para publicar · 2 con errores bloqueantes"; AC-11.4: sin pendientes, solo "Sin
pendientes" sin enlace; AC-11.5: cada cantidad mayor que cero enlaza al listado filtrado y su nombre
accesible empieza con el texto visible y dice qué abre (FR-007).
"""

from quini6.vistas_admin import ParteDato, dato_permisos, dato_sorteos


def test_con_listos_y_con_errores():
    dato = dato_sorteos(3, 2)
    assert not dato.sin_pendientes and dato.texto_sin_pendientes is None
    assert dato.partes == [
        ParteDato(
            3,
            "3 listos para publicar",
            "/administracion/concursos/?revision=listo",
            "3 listos para publicar: ver esos sorteos",
        ),
        ParteDato(
            2,
            "2 con errores bloqueantes",
            "/administracion/concursos/?revision=con_errores",
            "2 con errores bloqueantes: ver esos sorteos",
        ),
    ]


def test_singular_y_cero_sin_enlace():
    listos, errores = dato_sorteos(1, 0).partes
    assert listos.texto == "1 listo para publicar"
    assert listos.nombre_accesible == "1 listo para publicar: ver ese sorteo"
    assert errores == ParteDato(0, "0 con errores bloqueantes")


def test_sin_pendientes():
    dato = dato_sorteos(0, 0)
    assert dato.sin_pendientes and dato.partes == []
    assert dato.texto_sin_pendientes == "Sin pendientes"


def test_cuentas_administradoras_sin_enlace():
    assert dato_permisos(2).partes == [ParteDato(2, "2 cuentas administradoras")]
    assert dato_permisos(1).partes == [ParteDato(1, "1 cuenta administradora")]
