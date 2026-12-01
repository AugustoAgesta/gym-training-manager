import sqlite3
import sys
import os

def get_ruta_bd():
    """Devuelve la ruta de la base de datos, sea ejecutando con Python o como .exe empaquetado."""
    if getattr(sys, 'frozen', False):
        directorio = os.path.dirname(sys.executable)
    else:
        # Corriendo como script Python normal
        directorio = os.path.dirname(os.path.abspath(__file__))
        directorio = os.path.dirname(directorio)  # sube un nivel desde database/ a la raíz
    return os.path.join(directorio, "gimnasio.db")

def get_db_connection():
    conexion = sqlite3.connect(get_ruta_bd())
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion
