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
    """Crea un atleta desde la interfaz"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    cursor.execute("INSERT INTO atletas (nombre) VALUES (?)", (nombre,))
    conexion.commit()
    conexion.close()
    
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

#Eliminar atleta y sus rutinas
def eliminar_atleta_ui(id_atleta):
    """Elimina un atleta y todo su contenido"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("DELETE FROM ejercicios WHERE sesion_id IN (SELECT id FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id IN (SELECT id FROM rutinas WHERE atleta_id = ?)))", (id_atleta,))
    cursor.execute("DELETE FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id IN (SELECT id FROM rutinas WHERE atleta_id = ?))", (id_atleta,))
    cursor.execute("DELETE FROM semanas WHERE rutina_id IN (SELECT id FROM rutinas WHERE atleta_id = ?)", (id_atleta,))
    cursor.execute("DELETE FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    cursor.execute("DELETE FROM atletas WHERE id = ?", (id_atleta,))
    
    conexion.commit()
    conexion.close()