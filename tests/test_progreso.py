import csv
from contextlib import closing
from datetime import date
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from models.progreso import (
    editar_progreso_ui, eliminar_progreso_ui, puntos_grafica,
    registrar_progreso_ui, ver_progreso_ui,
)
from ui.progreso import filtrar_registros, guardar_csv


class TestHistorial(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = Path(carpeta.name)
        self.archivo = self.carpeta / "pruebas.db"
        with closing(sqlite3.connect(self.archivo)) as conexion, conexion:
            conexion.execute("""CREATE TABLE progreso (
                id INTEGER PRIMARY KEY, atleta_id INTEGER, ejercicio TEXT, peso TEXT, pr TEXT,
                rm1 TEXT, rpe TEXT, rir TEXT, fecha TEXT, notas TEXT)""")
        parche = patch("models.progreso.get_db_connection", lambda: sqlite3.connect(self.archivo))
        parche.start()
        self.addCleanup(parche.stop)

    def agregar(self, fecha, peso="82,5", rm1="", ejercicio="Sentadilla", notas="", atleta=1):
        return registrar_progreso_ui(atleta, ejercicio, peso, "4-2", rm1, "", "", fecha, notas)

    def test_campos_fecha_y_crud(self):
        ident = self.agregar("29/02/2024", notas="Pausa")
        self.assertEqual(ver_progreso_ui(1)[0][2:9], ("82.5", "4-2", "-", "-", "-", "29/02/2024", "Pausa"))
        with self.assertRaises(ValueError):
            self.agregar("29/02/2025")
        with self.assertRaises(ValueError):
            self.agregar("01/03/2026", peso="inf")
        with self.assertRaises(ValueError):
            editar_progreso_ui(ident, 2, "Banca", "40", "", "", "", "", "01/02/2026", "")
        editar_progreso_ui(ident, 1, "Banca", "40", "", "", "", "", "01/02/2026", "")
        self.assertEqual(ver_progreso_ui(1)[0][1], "Banca")
        eliminar_progreso_ui(ident)
        self.assertEqual(ver_progreso_ui(1), [])

    def test_orden_filtros_y_mediciones_por_metrica(self):
        self.agregar("01/01/2026", peso="80-85", rm1="95")
        self.agregar("31/12/2025", peso="76", ejercicio="sentadilla")
        self.agregar("02/02/2026", peso="77", atleta=2)
        with closing(sqlite3.connect(self.archivo)) as conexion, conexion:
            conexion.execute("""INSERT INTO progreso (atleta_id, ejercicio, fecha, peso)
                                VALUES (1, 'Sentadilla','32/12/2026','130')""")
        historial = ver_progreso_ui(1)
        self.assertEqual([r[7] for r in historial], ["01/01/2026", "31/12/2025", "32/12/2026"])
        self.assertEqual(filtrar_registros(historial, "SENT", 30, date(2026, 1, 30)), historial[:1])
        self.assertEqual(puntos_grafica(historial, "sentadilla", "Peso"), ([(date(2025, 12, 31), 76)], 2))
        self.assertEqual(puntos_grafica(historial, "Sentadilla", "1RM"), ([(date(2026, 1, 1), 95)], 2))

    def test_csv_filtrado_con_acentos_y_saltos_de_linea(self):
        self.agregar("27/01/2026", notas="Técnica; sólida\nPausa")
        self.agregar("20/01/2026", ejercicio="Banca", notas="=SUM(A1)")
        lista = filtrar_registros(ver_progreso_ui(1), "sentadilla")
        salida = self.carpeta / "historial.csv"
        guardar_csv(salida, "Andrés", lista)
        with salida.open(encoding="utf-8-sig", newline="") as archivo:
            filas = list(csv.DictReader(archivo, delimiter=";"))
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["Atleta"], "Andrés")
        self.assertEqual(filas[0]["Notas"], "Técnica; sólida\nPausa")
        with self.assertRaises(ValueError):
            guardar_csv(self.archivo, "Andrés", lista)
        self.assertEqual(len(ver_progreso_ui(1)), 2)
