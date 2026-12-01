import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.conexion import get_db_connection
from database.schema import crear_tablas
from models.atleta import crear_atleta_ui, editar_atleta_ui, eliminar_atleta_ui, obtener_plantel
from models.rutina import (
    crear_rutina_ui, duplicar_rutina_ui, eliminar_rutina_por_id, obtener_catalogo_rutinas,
)


class PlantelTests(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        ruta = patch("database.conexion.get_ruta_bd", return_value=str(Path(temporal.name) / "gimnasio.db"))
        ruta.start()
        self.addCleanup(ruta.stop)
        crear_tablas()
        self.uno = crear_atleta_ui("  Andrea  ")
        self.dos = crear_atleta_ui("Andrea")

    def test_copia_semanas_descansos_y_variantes_independientes(self):
        origen = crear_rutina_ui(self.uno, "Fuerza", 2, 2, True, 1)
        with closing(get_db_connection()) as db, db:
            for numero_semana, id_sesion in db.execute("""
                SELECT w.numero, s.id FROM semanas w JOIN sesiones s ON w.id = s.semana_id
                WHERE w.rutina_id = ? AND s.numero = '1'
            """, (origen,)):
                for tipo in ("top_set", "back_off"):
                    db.execute("""
                        INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo)
                        VALUES (?, 'Sentadilla', '1', '3', ?, '8', '2', ?)
                    """, (id_sesion, str(80 + numero_semana), tipo))
        copia = duplicar_rutina_ui(origen, self.dos, "Fuerza B")
        with closing(get_db_connection()) as db:
            def contenido(id_rutina):
                return db.execute("""
                    SELECT w.numero, s.numero, e.nombre, e.series, e.repeticiones, e.peso, e.rpe, e.rir, e.tipo
                    FROM semanas w JOIN sesiones s ON w.id = s.semana_id
                    LEFT JOIN ejercicios e ON e.sesion_id = s.id
                    WHERE w.rutina_id = ? ORDER BY w.numero, s.id, e.id
                """, (id_rutina,)).fetchall()

            self.assertEqual(contenido(origen), contenido(copia))
            self.assertEqual([r[1] for r in contenido(copia)], ["1", "1", "REST", "2"] * 2)
            eliminar_rutina_por_id(origen)
            self.assertEqual(len(contenido(copia)), 8)
        self.assertEqual(obtener_catalogo_rutinas(), [(copia, "Fuerza B", self.dos, "Andrea", 2, 4)])

    def test_eliminar_atleta_incluye_historial_y_respeta_homonimos(self):
        crear_rutina_ui(self.uno, "Bloque", 1, 2, False, 0)
        with closing(get_db_connection()) as db, db:
            db.executemany("INSERT INTO progreso (atleta_id, ejercicio) VALUES (?, 'Peso muerto')",
                           [(self.uno,), (self.uno,), (self.dos,)])
        self.assertEqual(obtener_plantel(), [(self.uno, "Andrea", 1, 2), (self.dos, "Andrea", 0, 1)])
        eliminar_atleta_ui(self.uno)
        editar_atleta_ui(self.dos, "Andrea Ruiz")
        self.assertEqual(obtener_plantel(), [(self.dos, "Andrea Ruiz", 0, 1)])
        with closing(get_db_connection()) as db:
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("SELECT atleta_id FROM progreso").fetchall(), [(self.dos,)])

    def test_errores_en_sesiones_revierten_todo_el_bloque(self):
        with closing(get_db_connection()) as db, db:
            db.execute("""
                CREATE TRIGGER falla BEFORE INSERT ON sesiones WHEN NEW.numero = '2'
                BEGIN SELECT RAISE(ABORT, 'sesión no disponible'); END
            """)
        with self.assertRaises(sqlite3.IntegrityError):
            crear_rutina_ui(self.uno, "Incompleta", 2, 3, False, 0)
        with closing(get_db_connection()) as db:
            for tabla in ("rutinas", "semanas", "sesiones"):
                self.assertEqual(db.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0], 0)

    def test_valida_campos_referencias_y_descanso(self):
        for datos in [(" ", 2, 3, False, 0), ("Técnica", 0, 3, False, 0), ("Técnica", 2, 3, True, 4)]:
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                crear_rutina_ui(self.uno, *datos)
        with self.assertRaises(ValueError):
            crear_rutina_ui(-1, "Bloque", 1, 1, False, 0)
        with self.assertRaises(ValueError):
            duplicar_rutina_ui(-1, self.uno, "Copia")
        self.assertEqual(obtener_catalogo_rutinas(), [])
