"""Respaldo consistente de SQLite y revisión de registros de versiones anteriores."""
import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from database.conexion import get_db_connection


def respaldar(carpeta):
    carpeta = Path(carpeta)
    nombre = datetime.now().strftime("gimnasio-%Y%m%d-%H%M%S-%f.db")
    destino = carpeta / nombre
    with TemporaryDirectory(dir=carpeta) as temporal:
        copia = Path(temporal) / nombre
        with closing(get_db_connection()) as origen, closing(sqlite3.connect(copia)) as salida:
            origen.backup(salida)
            if salida.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise sqlite3.DatabaseError("SQLite no pudo verificar la copia.")
        # Publicar el archivo completo sin sobrescribir otro respaldo existente.
        if os.name == "nt":
            copia.rename(destino)
        else:
            os.link(copia, destino)
    return destino


def registros_sin_atleta():
    with closing(get_db_connection()) as db:
        return db.execute("""
            SELECT p.id, p.atleta_id, p.ejercicio, p.fecha, p.peso
              FROM progreso p LEFT JOIN atletas a ON a.id = p.atleta_id
             WHERE a.id IS NULL ORDER BY p.atleta_id, p.id
        """).fetchall()


def asignar_registro(registro_id, atleta_id):
    with closing(get_db_connection()) as db, db:
        resultado = db.execute("""
            UPDATE progreso SET atleta_id = ?
             WHERE id = ?
               AND NOT EXISTS (SELECT 1 FROM atletas WHERE id = progreso.atleta_id)
               AND EXISTS (SELECT 1 FROM atletas WHERE id = ?)
        """, (atleta_id, registro_id, atleta_id))
        if not resultado.rowcount:
            raise ValueError("El registro o el atleta cambió. Volvé a revisar la lista.")
