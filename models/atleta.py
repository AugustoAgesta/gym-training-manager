from contextlib import closing

from database.conexion import get_db_connection

#Registrar atleta
def registrar_atleta():
    """Registra un nuevo atleta en la BD"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    nombre = input("Nombre del atleta: ")
    
    print("Estas seguro que quieres registrar este atleta? (s/n)")
    
    confirmacion = input().lower()
    while confirmacion not in ["s", "n"]:
        print("Opcion no valida. Ingresa 's' para confirmar o 'n' para cancelar.")
        confirmacion = input().lower()
        
    if confirmacion == "n": 
        print("Registro de atleta cancelado.")
        salida = input("Presiona Enter para continuar...")
        conexion.close()
        return      
    else:
        cursor.execute("INSERT INTO atletas (nombre) VALUES (?)", (nombre,))
        conexion.commit()
        salida = input("Atleta registrado. Presiona Enter para continuar...")
    conexion.close()
    
#registrar atleta ui
def crear_atleta_ui(nombre):
    """Crea un atleta y devuelve su identificador."""
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("Ingresá el nombre del atleta.")
    with closing(get_db_connection()) as db, db:
        return db.execute("INSERT INTO atletas (nombre) VALUES (?)", (nombre,)).lastrowid


def editar_atleta_ui(id_atleta, nombre):
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("Ingresá el nombre del atleta.")
    with closing(get_db_connection()) as db, db:
        if not db.execute("UPDATE atletas SET nombre = ? WHERE id = ?", (nombre, id_atleta)).rowcount:
            raise ValueError("El atleta ya no está disponible.")
    
#ver atletas
def ver_atletas():
    """Muestra los atletas disponibles en la BD"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("SELECT id, nombre FROM atletas")
    atletas = cursor.fetchall()
    
    if not atletas:
        print("No hay atletas registrados.")
    else:
        print("Atletas registrados:")
        for atleta in atletas:
            print(f"{atleta[0]}. {atleta[1]}")
        salida = input("Presiona Enter para continuar...")
    conexion.close()
    
#seleccionar atleta
def seleccionar_atleta():
    """Selecciona id de atleta en la BD"""
    conexion = get_db_connection()
    cursor = conexion.cursor()

    cursor.execute("SELECT id, nombre FROM atletas")
    atletas = cursor.fetchall()
    
    if not atletas:
        print("No hay atletas registrados.")
    else:
        print("Atletas registrados:")
        for atleta in atletas:
            print(f"{atleta[0]}. {atleta[1]}")
            
        print("0. Volver al menu principal")
        
        id_atleta = input("Ingresa el ID del atleta: ")
        while not id_atleta.isdigit() or (int(id_atleta) not in [r[0] for r in atletas] and id_atleta != "0"):
            print("ID no valido.")
            id_atleta = input("ID del atleta:")
        
        if id_atleta == "0":
            conexion.close()
            return
        
        conexion.close()
        return int(id_atleta)
    conexion.close()
    
#obtener atletas
def obtener_atletas():
    """Retorna todos los atletas"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("SELECT id, nombre FROM atletas ORDER BY nombre")
    atletas = cursor.fetchall()
    conexion.close()
    return atletas

def obtener_plantel():
    """Obtiene las cantidades sin multiplicar registros al cruzar rutinas y progreso."""
    with closing(get_db_connection()) as db:
        return db.execute("""
            SELECT a.id, a.nombre, COALESCE(r.cantidad, 0), COALESCE(p.cantidad, 0)
            FROM atletas a
            LEFT JOIN (SELECT atleta_id, COUNT(*) AS cantidad FROM rutinas GROUP BY atleta_id) r
                ON r.atleta_id = a.id
            LEFT JOIN (SELECT atleta_id, COUNT(*) AS cantidad FROM progreso GROUP BY atleta_id) p
                ON p.atleta_id = a.id
            ORDER BY a.nombre COLLATE NOCASE, a.id
        """).fetchall()


def eliminar_atleta_ui(id_atleta):
    """Elimina también los entrenamientos y el historial, en una sola transacción."""
    with closing(get_db_connection()) as db, db:
        db.execute("""
            DELETE FROM ejercicios WHERE sesion_id IN (
                SELECT s.id FROM sesiones s JOIN semanas w ON w.id = s.semana_id
                JOIN rutinas r ON r.id = w.rutina_id WHERE r.atleta_id = ?
            )
        """, (id_atleta,))
        db.execute("""
            DELETE FROM sesiones WHERE semana_id IN (
                SELECT w.id FROM semanas w JOIN rutinas r ON r.id = w.rutina_id
                WHERE r.atleta_id = ?
            )
        """, (id_atleta,))
        db.execute("DELETE FROM semanas WHERE rutina_id IN (SELECT id FROM rutinas WHERE atleta_id = ?)", (id_atleta,))
        db.execute("DELETE FROM rutinas WHERE atleta_id = ?", (id_atleta,))
        db.execute("DELETE FROM progreso WHERE atleta_id = ?", (id_atleta,))
        db.execute("DELETE FROM atletas WHERE id = ?", (id_atleta,))
