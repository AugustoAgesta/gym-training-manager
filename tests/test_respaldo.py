from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from database.conexion import get_db_connection
from database.respaldo import asignar_registro, registros_sin_atleta, respaldar
from database.schema import crear_tablas
from models.panel import resumen_inicio


class CopiaYCompatibilidad(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(self.enterContext(TemporaryDirectory()))
        self.ruta = self.carpeta / "gimnasio.db"
        self.enterContext(patch("database.conexion.get_ruta_bd", return_value=str(self.ruta)))
        crear_tablas()
        with closing(sqlite3.connect(self.ruta)) as db, db:
            db.execute("INSERT INTO atletas VALUES (1, 'Atleta de prueba')")
            db.execute("INSERT INTO progreso (atleta_id, ejercicio) VALUES (42, 'Press')")

    def test_revision_manual_de_datos_heredados(self):
        self.assertEqual(resumen_inicio()[0], (1, 0, 0))
        pendiente, = registros_sin_atleta()
        with self.assertRaises(ValueError):
            asignar_registro(pendiente[0], 999)
        self.assertEqual(registros_sin_atleta(), [pendiente])
        asignar_registro(pendiente[0], 1)
        self.assertEqual(registros_sin_atleta(), [])
        self.assertEqual(resumen_inicio()[0], (1, 0, 1))
        with self.assertRaises(ValueError):
            asignar_registro(pendiente[0], 1)

    def test_respaldo_incluye_historial_heredado(self):
        destino = respaldar(self.carpeta)
        self.assertNotEqual(destino, self.ruta)
        with closing(sqlite3.connect(destino)) as copia:
            self.assertEqual(copia.execute("SELECT atleta_id FROM progreso").fetchall(), [(42,)])
            self.assertEqual(copia.execute("PRAGMA integrity_check").fetchone(), ("ok",))
        self.assertNotEqual(respaldar(self.carpeta), destino)

    def test_migracion_idempotente_y_nuevas_referencias(self):
        with closing(get_db_connection()) as db, db:
            db.execute("ALTER TABLE ejercicios DROP COLUMN tipo")
        crear_tablas()
        crear_tablas()
        with closing(get_db_connection()) as db, db:
            col = [c[1] for c in db.execute("PRAGMA table_info(ejercicios)")]
            self.assertEqual(col.count("tipo"), 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO progreso (atleta_id, ejercicio) VALUES (99, 'Press')")
        self.assertEqual(len(registros_sin_atleta()), 1)
