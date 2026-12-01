from contextlib import closing

from database.conexion import get_db_connection


def resumen_inicio():
    with closing(get_db_connection()) as db, db:
        db.execute("BEGIN")
        totales = db.execute("""
            SELECT (SELECT COUNT(*) FROM atletas),
                   (SELECT COUNT(*) FROM rutinas JOIN atletas ON atletas.id = rutinas.atleta_id),
                   (SELECT COUNT(*) FROM progreso JOIN atletas ON atletas.id = progreso.atleta_id)
        """).fetchone()
        rutinas = db.execute("""
            SELECT r.id, r.nombre, a.nombre, COUNT(s.id)
              FROM rutinas r JOIN atletas a ON a.id = r.atleta_id
              LEFT JOIN semanas s ON s.rutina_id = r.id
             GROUP BY r.id ORDER BY r.id DESC LIMIT 5
        """).fetchall()
        marcas = db.execute("""
            SELECT a.id, p.ejercicio, a.nombre, p.peso, p.fecha
              FROM progreso p JOIN atletas a ON a.id = p.atleta_id
             ORDER BY p.id DESC LIMIT 5
        """).fetchall()
    return totales, rutinas, marcas
