from contextlib import closing

from database.conexion import get_db_connection
from models.atleta import seleccionar_atleta

#crear rutina
def crear_rutina():
    """Crea una nueva rutina en la BD"""
    id_atleta = seleccionar_atleta()
    
    if id_atleta == None:
        return
    
    nombre_rutina = input("Nombre de la rutina/protocolo: ")
    
    print("Estas seguro que quieres crear esta rutina? (s/n)")
    
    confirmacion = input().lower()
    while confirmacion not in ["s", "n"]:
        print("Opcion no valida. Ingresa 's' para confirmar o 'n' para cancelar.")
        confirmacion = input().lower()   
        
    if confirmacion == "n": 
        print("Creacion de rutina cancelada.")
        salida = input("Presiona Enter para continuar...")
        return      
    else:
        cantidad_semanas = input("Cuantas semanas tendra el bloque?: ")
        while not cantidad_semanas.isdigit() or int(cantidad_semanas) <= 0:
            print("La cantidad de semanas debe ser numero y al menos 1.")
            cantidad_semanas = input("Cuantas semanas tendra el bloque?: ")
        
        cantidad_semanas = int(cantidad_semanas)
        
        cant_sesiones = input("Cuantas sesiones tendra cada semana?: ")
        
        while not cant_sesiones.isdigit() or int(cant_sesiones) <= 0:
            print("La cantidad de seisones debe ser numero y al menos 1.")
            cant_sesiones = input("Cuantas sesiones tendra cada semana?: ")
        
        cant_sesiones = int(cant_sesiones)
        print("La semana tiene un rest day? (s/n)")
        restday = input().lower()
        while restday not in ["s", "n"]:
            print("Opcion no valida. Ingresa 's' para confirmar o 'n' para denegar.")
            restday = input().lower() 
            
        donde = 0
        if restday == "s":
            donde = input("Despues de que sesion va el rest day?: ")
            while not donde.isdigit() or not (1 <= int(donde) <= cant_sesiones):
                print("Lugar invalido, vuelva a ingresar porfavor.")
                donde = input("Despues de que sesion va el rest day?: ")
            donde = int(donde)
            
        try:
            crear_rutina_ui(id_atleta, nombre_rutina, cantidad_semanas, cant_sesiones, restday == "s", donde)
        except ValueError as error:
            print(error)
            return
        input("Rutina creada. Presiona Enter para continuar...")

#Crear rutina desde interfaz
def crear_rutina_ui(id_atleta, nombre_rutina, cantidad_semanas, cant_sesiones, tiene_rest, donde):
    """Crea el bloque completo o revierte toda la operación."""
    if not isinstance(cantidad_semanas, int) or cantidad_semanas < 1:
        raise ValueError("Ingresá una cantidad de semanas mayor que cero.")
    if not isinstance(cant_sesiones, int) or cant_sesiones < 1:
        raise ValueError("Ingresá una cantidad de sesiones mayor que cero.")
    if tiene_rest and (not isinstance(donde, int) or not 1 <= donde <= cant_sesiones):
        raise ValueError("El descanso debe ir después de una sesión de la semana.")
    if cantidad_semanas * (cant_sesiones + bool(tiene_rest)) > 10_000:
        raise ValueError("El bloque supera las 10.000 sesiones. Revisá las cantidades.")

    with closing(get_db_connection()) as db, db:
        id_rutina = _insertar_rutina(db, id_atleta, nombre_rutina)
        dias = [str(numero) for numero in range(1, cant_sesiones + 1)]
        if tiene_rest:
            dias.insert(donde, "REST")
        for semana in range(1, cantidad_semanas + 1):
            id_semana = db.execute("INSERT INTO semanas (rutina_id, numero) VALUES (?, ?)", (id_rutina, semana)).lastrowid
            db.executemany("INSERT INTO sesiones (semana_id, numero) VALUES (?, ?)", ((id_semana, dia) for dia in dias))
        return id_rutina


def _insertar_rutina(db, id_atleta, nombre):
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("Ingresá el nombre de la rutina.")
    # La comprobación y el alta usan la misma sentencia, incluso en bases antiguas.
    cursor = db.execute("""
        INSERT INTO rutinas (nombre, atleta_id)
        SELECT ?, id FROM atletas WHERE id = ?
    """, (nombre, id_atleta))
    if not cursor.rowcount:
        raise ValueError("El atleta ya no está disponible.")
    return cursor.lastrowid


def duplicar_rutina_ui(id_origen, id_atleta, nombre):
    """Copia la estructura, los descansos y las variantes de cada semana a un bloque independiente."""
    with closing(get_db_connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM rutinas WHERE id = ?", (id_origen,)).fetchone():
            raise ValueError("La rutina de origen ya no está disponible.")
        id_nueva = _insertar_rutina(db, id_atleta, nombre)
        semanas = db.execute("SELECT id, numero FROM semanas WHERE rutina_id = ? ORDER BY numero, id", (id_origen,))
        for id_semana, numero_semana in semanas:
            nueva_semana = db.execute("INSERT INTO semanas (rutina_id, numero) VALUES (?, ?)", (id_nueva, numero_semana)).lastrowid
            sesiones = db.execute("SELECT id, numero FROM sesiones WHERE semana_id = ? ORDER BY id", (id_semana,))
            for id_sesion, numero_sesion in sesiones:
                nueva_sesion = db.execute("INSERT INTO sesiones (semana_id, numero) VALUES (?, ?)", (nueva_semana, numero_sesion)).lastrowid
                db.execute("""
                    INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo)
                    SELECT ?, nombre, series, repeticiones, peso, rpe, rir, tipo
                    FROM ejercicios WHERE sesion_id = ? ORDER BY id
                """, (nueva_sesion, id_sesion))
        return id_nueva

#ver rutinas
def ver_rutinas():
    """Muestra las rutinas disponibles en la BD"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("No hay rutinas registradas para el atleta dado.")
    else:
        print("Rutinas disponibles:")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        print("0. Volver")
            
        id_rutina = input("Selecciona una rutina: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido")
            id_rutina = input("Selecciona una rutina valida: ")
        
        if id_rutina == "0":
                conexion.close()
                return
            
        id_rutina = int(id_rutina)
        
        cursor.execute("SELECT id, numero FROM semanas WHERE rutina_id = ?", (id_rutina,))
        semanas = cursor.fetchall()
        
        for semana in semanas:
            id_semana = semana[0]
            print(f"\n--- Semana {semana[1]} ---")
            cursor.execute("SELECT id, numero FROM sesiones WHERE semana_id = ?", (id_semana,))
            sesiones = cursor.fetchall()
            for sesion in sesiones:
                id_sesion = sesion[0]
                print(f"\n   Sesion {sesion[1]}:")
                cursor.execute("SELECT nombre, series, repeticiones, peso, rpe, rir FROM ejercicios WHERE sesion_id = ?", (id_sesion,))
                ejercicios = cursor.fetchall()
                for ejercicio in ejercicios:
                    print(f"    Nombre: {ejercicio[0]} | series: {ejercicio[1]} | repeticiones: {ejercicio[2]} | peso: {ejercicio[3]} | RPE: {ejercicio[4]} | RIR: {ejercicio[5]}")
    conexion.close()
    salida = input("Presiona Enter para continuar...")

#eliminar rutina
def eliminar_rutina():
    """Elimina una rutina de la BD"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("SELECT id, nombre FROM rutinas")
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("No hay rutinas para eliminar.")
    else:
        print("Rutinas disponibles:")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        
        print("0. Volver al menu principal")
        
        id_rutina = input("Ingresa el ID de la rutina a eliminar: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina:")
        
        if id_rutina == "0":
            conexion.close()
            return
        
        id_rutina = int(id_rutina)
        print("Estas seguro que quieres eliminar esta rutina? Se eliminaran tambien los ejercicios asociados. (s/n)")
        confirmacion = input().lower()
        while confirmacion not in ["s", "n"]:
            print("Opcion no valida. Ingresa 's' para confirmar o 'n' para cancelar.")
            confirmacion = input().lower()
        if confirmacion == "s":
            cursor.execute("DELETE FROM ejercicios WHERE sesion_id IN (SELECT id FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id = ?))", (id_rutina,))
            cursor.execute("DELETE FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id = ?)", (id_rutina,))
            cursor.execute("DELETE FROM semanas WHERE rutina_id = ?", (id_rutina,))
            cursor.execute("DELETE FROM rutinas WHERE id = ?", (id_rutina,))
            conexion.commit()
            print("Rutina eliminada.")
            salida = input("Presiona Enter para continuar...")
        elif confirmacion == "n":
            print("Eliminacion cancelada.")
            salida = input("Presiona Enter para continuar...")
    conexion.close()

#Eliminar rutina ui
def eliminar_rutina_por_id(id_rutina):
    """Elimina una rutina y todo su contenido desde la interfaz."""
    with closing(get_db_connection()) as db, db:
        db.execute("DELETE FROM ejercicios WHERE sesion_id IN (SELECT id FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id = ?))", (id_rutina,))
        db.execute("DELETE FROM sesiones WHERE semana_id IN (SELECT id FROM semanas WHERE rutina_id = ?)", (id_rutina,))
        db.execute("DELETE FROM semanas WHERE rutina_id = ?", (id_rutina,))
        db.execute("DELETE FROM rutinas WHERE id = ?", (id_rutina,))
    
#editar rutina
def editar_rutina():
    """Edita una rutina existente"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("No hay rutinas para el atleta dado.")
    else:
        print("Rutinas disponibles:")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        
        print("0. Volver al menu principal")
        
        id_rutina = input("Ingresa el ID de la rutina a editar: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina:")
        
        if id_rutina == "0":
            conexion.close()
            return
        
        id_rutina = int(id_rutina)
        print(f"****Rutina '{[r[1] for r in rutinas if r[0] == id_rutina][0]}':")
        
        cursor.execute("SELECT nombre FROM rutinas WHERE id = ?", (id_rutina,))
        dato = cursor.fetchone()
        
        nuevo_nombre = input(f"Nombre (Enter para mantener '{dato[0]}'): ")
        if nuevo_nombre == "":
            nuevo_nombre = dato[0]
        
        print("Estas seguro que quieres editar esta rutina? (s/n)")
        confirmacion = input().lower()
        while confirmacion not in ["s", "n"]:
            print("Opcion no valida. Ingresa 's' para confirmar o 'n' para cancelar.")
            confirmacion = input().lower()
        if confirmacion == "s":
            cursor.execute("UPDATE rutinas SET nombre = ? WHERE id = ?", (nuevo_nombre, id_rutina,))
            conexion.commit()
            print("Rutina editada.")
            salida = input("Presiona Enter para continuar...")
        elif confirmacion == "n":
            print("Edicion cancelada.")
            salida = input("Presiona Enter para continuar...")
    conexion.close()        
        
#editar rutina ui
def editar_rutina_ui(id_rutina, nuevo_nombre):
    nuevo_nombre = nuevo_nombre.strip()
    if not nuevo_nombre:
        raise ValueError("Ingresá el nombre de la rutina.")
    with closing(get_db_connection()) as db, db:
        if not db.execute("UPDATE rutinas SET nombre = ? WHERE id = ?", (nuevo_nombre, id_rutina)).rowcount:
            raise ValueError("La rutina ya no está disponible.")


def obtener_catalogo_rutinas():
    """Lista las rutinas por propietario, con semanas y sesiones de entrenamiento."""
    with closing(get_db_connection()) as db:
        return db.execute("""
            SELECT r.id, r.nombre, a.id, a.nombre, COUNT(DISTINCT w.id),
                   COUNT(CASE WHEN s.numero != 'REST' THEN 1 END)
            FROM rutinas r JOIN atletas a ON a.id = r.atleta_id
            LEFT JOIN semanas w ON w.rutina_id = r.id
            LEFT JOIN sesiones s ON s.semana_id = w.id
            GROUP BY r.id
            ORDER BY a.nombre COLLATE NOCASE, r.nombre COLLATE NOCASE, r.id
        """).fetchall()

#obtener rutinas
def obtener_rutinas():
    """Retorna todas las rutinas con el nombre del atleta"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT r.id, a.nombre, r.nombre 
        FROM rutinas r
        JOIN atletas a ON r.atleta_id = a.id
        ORDER BY a.nombre
    """)
    rutinas = cursor.fetchall()
    conexion.close()
    return rutinas

#obtener rutina especifica
def obtener_rutina_por_id(id_rutina):
    """Retorna los datos de una rutina específica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT r.id, r.nombre, r.atleta_id, a.nombre 
        FROM rutinas r
        JOIN atletas a ON r.atleta_id = a.id
        WHERE r.id = ?
    """, (id_rutina,))
    
    rutina = cursor.fetchone()
    conexion.close()
    return rutina

#obtener rutina completa
def obtener_rutina_completa(id_rutina):
    """Retorna todos los datos de una rutina específica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT r.id, r.nombre, r.atleta_id, a.nombre 
        FROM rutinas r
        JOIN atletas a ON r.atleta_id = a.id
        WHERE r.id = ?
    """, (id_rutina,))
    rutina = cursor.fetchone()
    
    cursor.execute("SELECT id, numero FROM semanas WHERE rutina_id = ?", (id_rutina,))
    semanas = cursor.fetchall()
    
    resultado = {
        "rutina": rutina,
        "semanas": []
        }
    
    for semana in semanas:
            id_semana = semana[0]
            cursor.execute("SELECT id, numero FROM sesiones WHERE semana_id = ?", (id_semana,))
            sesiones = cursor.fetchall()
            
            semana_data = {
                "semana": semana,
                "sesiones" : []
            }
            
            for sesion in sesiones:
                id_sesion = sesion[0]
                cursor.execute("SELECT nombre, series, repeticiones, peso, rpe, rir, tipo FROM ejercicios WHERE sesion_id = ?", (id_sesion,))
                ejercicios = cursor.fetchall()
                
                semana_data["sesiones"].append({
                    "sesion" : sesion,
                    "ejercicios" : ejercicios
                })
                
            resultado["semanas"].append(semana_data)
    conexion.close()
    return resultado
    
#sesiones de rutina
def obtener_sesiones_rutina(id_rutina):
    """Retorna las sesiones distintas de una rutina"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT DISTINCT s.numero 
        FROM sesiones s
        JOIN semanas sm ON s.semana_id = sm.id
        WHERE sm.rutina_id = ?
        ORDER BY s.numero
    """, (id_rutina,))
    
    sesiones = cursor.fetchall()
    conexion.close()
    return [s[0] for s in sesiones]

#obtener numeros de semana de una rutina
def obtener_semanas_rutina(id_rutina):
    """Retorna los números de semana de una rutina"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT numero FROM semanas 
        WHERE rutina_id = ?
        ORDER BY numero
    """, (id_rutina,))
    
    semanas = cursor.fetchall()
    conexion.close()
    return [s[0] for s in semanas]
