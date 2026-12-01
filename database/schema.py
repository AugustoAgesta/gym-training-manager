from contextlib import closing
from database.conexion import get_db_connection

def crear_tablas():
    with closing(get_db_connection()) as conexion, conexion:
        conexion.execute("BEGIN IMMEDIATE")
        _preparar_esquema(conexion)


def _preparar_esquema(cursor):

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS atletas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rutinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            atleta_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            FOREIGN KEY (atleta_id) REFERENCES atletas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS semanas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rutina_id INTEGER NOT NULL,
            numero INTEGER NOT NULL,
            FOREIGN KEY (rutina_id) REFERENCES rutinas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sesiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            semana_id INTEGER NOT NULL,
            numero TEXT NOT NULL,
            FOREIGN KEY (semana_id) REFERENCES semanas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ejercicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sesion_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            series TEXT,
            repeticiones TEXT,
            peso TEXT,
            rpe TEXT,
            rir TEXT,
            FOREIGN KEY (sesion_id) REFERENCES sesiones(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progreso (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            atleta_id INTEGER NOT NULL,
            ejercicio TEXT NOT NULL,
            peso TEXT,
            pr TEXT,
            rm1 TEXT,
            rpe TEXT,
            rir TEXT,
            fecha TEXT,
            notas TEXT,
            FOREIGN KEY (atleta_id) REFERENCES atletas(id)
        )
    """)
    
    columnas = {fila[1] for fila in cursor.execute("PRAGMA table_info(ejercicios)")}
    if "tipo" not in columnas:
        cursor.execute("ALTER TABLE ejercicios ADD COLUMN tipo TEXT DEFAULT 'normal'")
