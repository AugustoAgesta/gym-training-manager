import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.conexion import get_db_connection
from database.schema import crear_tablas
from models.ejercicio import (
    Prescripcion, actualizar_prescripcion, agregar_prescripciones, ejercicios_de_sesion,
    eliminar_prescripcion, sesiones_de_semana,
)


class EjerciciosPorSesionTest(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.db = Path(carpeta.name) / "prueba.db"
        ruta = patch("database.conexion.get_ruta_bd", return_value=self.db)
        ruta.start()
        self.addCleanup(ruta.stop)
        crear_tablas()
        with closing(get_db_connection()) as db, db:
            db.execute("INSERT INTO atletas VALUES (1, 'Atleta de prueba')")
            db.execute("INSERT INTO rutinas (id, nombre, atleta_id) VALUES (1, 'Bloque A', 1), (2, 'Bloque B', 1)")
            db.execute("INSERT INTO semanas VALUES (1, 1, 1), (2, 1, 2), (3, 2, 1)")
            db.execute("""
                INSERT INTO sesiones VALUES (1,1,'1'), (2,1,'REST'), (3,1,'2'),
                                            (4,2,'1'), (5,2,'REST'), (6,2,'2'), (7,3,'1')
            """)
        self.top = Prescripcion("top_set", "1", "3", "82,5", "8", "")
        self.back = Prescripcion("back_off", "3-4", "5", "70-75", "-12%", "1-2")

    def test_alta_combinada_y_descanso(self):
        agregar_prescripciones(1, " Banca ", [self.top, self.back], True)
        for sesion in [1, 4]:
            top, back = ejercicios_de_sesion(sesion)
            self.assertEqual(top.nombre, "Banca")
            self.assertEqual(top.carga.peso, "82.5")
            self.assertEqual(top.carga.rir, "-")
            self.assertEqual(back.carga, self.back)
        self.assertEqual(sesiones_de_semana(1, 2), [(4, "1"), (5, "REST"), (6, "2")])
        with self.assertRaises(ValueError):
            agregar_prescripciones(2, "Banca", [self.top], True)
        for sesion in (2, 3, 5, 6, 7):
            self.assertEqual(ejercicios_de_sesion(sesion), [])

    def test_todas_las_variantes_se_guardan_juntas(self):
        with self.assertRaises(ValueError):
            agregar_prescripciones(1, "Banca", [self.top, self.back._replace(series="0")], True)
        self.assertEqual(ejercicios_de_sesion(1), [])
        with closing(get_db_connection()) as db, db:
            db.execute("""
                CREATE TRIGGER prueba_fallo BEFORE INSERT ON ejercicios WHEN NEW.sesion_id = 4
                BEGIN SELECT RAISE(ABORT, 'fallo simulado'); END
            """)
        with self.assertRaises(sqlite3.IntegrityError):
            agregar_prescripciones(1, "Banca", [self.top, self.back], True)
        self.assertEqual(ejercicios_de_sesion(1), [])

    def test_edicion_y_borrado_por_variante_y_semana(self):
        agregar_prescripciones(1, "Banca", [self.top, self.back], True)
        agregar_prescripciones(1, "Banca", [self.top], False)
        agregar_prescripciones(3, "Banca", [self.top], False)
        agregar_prescripciones(7, "Banca", [self.top], False)
        primera, segunda, tercer = ejercicios_de_sesion(1)
        actualizar_prescripcion(segunda.id, "Banca pausada", self.back._replace(series="5"))
        self.assertEqual(ejercicios_de_sesion(4)[1].nombre, "Banca")
        self.assertEqual(ejercicios_de_sesion(1)[1].carga.series, "5")
        eliminar_prescripcion(primera.id, True)
        self.assertEqual([e.id for e in ejercicios_de_sesion(1)], [segunda.id, tercer.id])
        self.assertEqual([e.carga.tipo for e in ejercicios_de_sesion(4)], ["back_off"])
        self.assertTrue(ejercicios_de_sesion(3))
        self.assertTrue(ejercicios_de_sesion(7))
        eliminar_prescripcion(segunda.id)
        self.assertEqual([e.id for e in ejercicios_de_sesion(1)], [tercer.id])

    def test_datos_no_numericos_ni_rangos_invertidos(self):
        for modificacion in ({"peso": "inf"}, {"peso": "80-50"}, {"rir": "-1"},
                             {"rpe": "20"}, {"rpe": "9-8"}, {"repeticiones": "4-2"}):
            with self.subTest(modificacion=modificacion), self.assertRaises(ValueError):
                self.top._replace(**modificacion).validada()


if __name__ == "__main__":
    unittest.main()
