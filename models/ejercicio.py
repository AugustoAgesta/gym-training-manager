from contextlib import closing
from typing import NamedTuple


from database.conexion import get_db_connection
from utils.validaciones import es_valido_rango, es_valido_peso, es_valido_rir, es_valido_rpe, cargar_ejercicio
from models.atleta import seleccionar_atleta

#agregar ejercicio a rutina
def agregar_ejercicio():
    """Agrega un ejercicio a una rutina existente."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("Aun no hay rutinas registradas para el atleta dado.")
    else:
        print("Selecciona una rutina: ")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        print ("0. Volver al menu principal")
        
        id_rutina = input("ID de la rutina: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina: ")
        
        
        if id_rutina == "0":
            conexion.close()
            return
        
        cursor.execute("""
            SELECT DISTINCT s.numero 
            FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ?
            ORDER BY s.numero
            """, (id_rutina,))
        sesiones = cursor.fetchall()

        print("Selecciona el dia/sesion:")
        for sesion in sesiones:
            print(f"- {sesion[0]}")

        print("0. Volver")
        numero_sesion = input("Numero de sesion: ")
        
        valores_validos = [s[0] for s in sesiones]
        while numero_sesion not in valores_validos and numero_sesion != "0":
            print("Sesion no valida.")
            numero_sesion = input("Numero de sesion: ")
        
        if numero_sesion == "0":
            conexion.close()
            return
        
        id_rutina = int(id_rutina)
        
        nombre_ejercicio = input("Nombre del ejercicio: ")
        
        print("Tiene top set? [s/n]: ")
        opcion = input().lower()
        while opcion not in ['s', 'n']:
            print("Opcion no valida, ingrese s/n: ")
            opcion = input().lower()
        
        if opcion == "s":
            series, repeticiones, peso, rpe, rir = cargar_ejercicio()
            
            series = 1
            
            cursor.execute("""
            SELECT s.id FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))

            sesiones_destino = cursor.fetchall()

            for sesion in sesiones_destino:
                cursor.execute("INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                          (sesion[0], nombre_ejercicio, series, repeticiones, peso, rpe, rir, "top_set"))
        
            conexion.commit()
            
            
        print("Tiene back off's? [s/n]: ")
        opcion1 = input().lower()
        while opcion1 not in ['s', 'n']:
            print("Opcion no valida, ingrese s/n: ")
            opcion1 = input().lower()
        
        if opcion1 == "s":
            series, repeticiones, peso, rpe, rir = cargar_ejercicio()
            
            cursor.execute("""
            SELECT s.id FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))

            sesiones_destino = cursor.fetchall()

            for sesion in sesiones_destino:
                cursor.execute("INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                          (sesion[0], nombre_ejercicio, series, repeticiones, peso, rpe, rir, "back_off"))
        
            conexion.commit()
        
        
        if (opcion == 'n' and opcion1 == 'n'):
            series, repeticiones, peso, rpe, rir = cargar_ejercicio()
            
            cursor.execute("""
            SELECT s.id FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))

            sesiones_destino = cursor.fetchall()

            for sesion in sesiones_destino:
                cursor.execute("INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                          (sesion[0], nombre_ejercicio, series, repeticiones, peso, rpe, rir, "normal"))
        
            conexion.commit()
        salida = input("****Ejercicio agregado. Presiona Enter para continuar...")
    conexion.close()


#ver ejercicios de una rutina                  
def ver_ejercicios():
    """Muestra los ejercicios de una rutina seleccionada."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("Aun no hay rutinas registradas para el atleta dado.")
    else:
        
        print("Selecciona una rutina: ")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        print ("0. Volver al menu principal")
        
        id_rutina = input("ID de la rutina: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina: ")
        
        
        if id_rutina == "0":
            conexion.close()
            return
        
        cursor.execute("""
            SELECT DISTINCT s.numero 
            FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ?
            ORDER BY s.numero
            """, (id_rutina,))
        sesiones = cursor.fetchall()

        print("Selecciona el dia/sesion:")
        for sesion in sesiones:
            print(f"- {sesion[0]}")

        print("0. Volver")
        numero_sesion = input("Numero de sesion: ")
        
        valores_validos = [s[0] for s in sesiones]
        while numero_sesion not in valores_validos and numero_sesion != "0":
            print("Sesion no valida.")
            numero_sesion = input("Numero de sesion: ")
        
        if numero_sesion == "0":
            conexion.close()
            return
        
        id_rutina = int(id_rutina)
        cursor.execute("SELECT id, numero FROM semanas WHERE rutina_id = ? ORDER BY numero", (id_rutina,))
        semanas = cursor.fetchall()

        print(f"Ejercicios para la rutina '{[r[1] for r in rutinas if r[0] == id_rutina][0]}':")

        for semana in semanas:
            print(f"\n--- Semana {semana[1]} ---")
            cursor.execute("""
                SELECT nombre, series, repeticiones, peso, rpe, rir, tipo
                FROM ejercicios e
                JOIN sesiones s ON e.sesion_id = s.id
                WHERE s.semana_id = ? AND s.numero = ?
            """, (semana[0], numero_sesion))
            ejercicios = cursor.fetchall()
    
            if not ejercicios:
                print("  Sin ejercicios.")
            else:
                for ejercicio in ejercicios:
                    print(f"  [{ejercicio[6]}] {ejercicio[0]} | Series: {ejercicio[1]} | Reps: {ejercicio[2]} | Peso: {ejercicio[3]} | RPE: {ejercicio[4]} | RIR: {ejercicio[5]}")

        conexion.close()
        salida = input("Presiona Enter para continuar...")
        
#eliminar ejercicio de una rutina
def eliminar_ejercicio():
    """Elimina un ejercicio de una rutina seleccionada."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("Aun no hay rutinas registradas para el atleta dado.")
    else:
        print("Selecciona una rutina: ")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        print ("0. Volver al menu principal")
        
        id_rutina = input("ID de la rutina: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina: ")
        
        
        if id_rutina == "0":
            conexion.close()
            return

        id_rutina = int(id_rutina)
        cursor.execute("""
            SELECT DISTINCT s.numero 
            FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ?
            ORDER BY s.numero
            """, (id_rutina,))
        sesiones = cursor.fetchall()

        print("Selecciona el dia/sesion:")
        for sesion in sesiones:
            print(f"- {sesion[0]}")
        print("0. Volver")

        numero_sesion = input("Numero de sesion: ")
        valores_validos = [s[0] for s in sesiones]
        while numero_sesion not in valores_validos and numero_sesion != "0":
            print("Sesion no valida.")
            numero_sesion = input("Numero de sesion: ")

        if numero_sesion == "0":
            conexion.close()
            return
        
        
        cursor.execute("""
            SELECT DISTINCT nombre FROM ejercicios e
            JOIN sesiones s ON e.sesion_id = s.id
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))
        ejercicios = cursor.fetchall()

        if not ejercicios:
            print("No hay ejercicios en esta sesion.")
        else:
            print("Ejercicios:")
            for i, ej in enumerate(ejercicios, 1):
                print(f"{i}. {ej[0]}")
            print("0. Volver")
    
            opcion = input("Numero del ejercicio a eliminar: ")
            valores_ej = [str(i) for i in range(1, len(ejercicios) + 1)]
            while opcion not in valores_ej and opcion != "0":
                print("Opcion no valida.")
                opcion = input("Numero del ejercicio a eliminar: ")
    
            if opcion == "0":
                conexion.close()
                return
    
            nombre_ejercicio = ejercicios[int(opcion) - 1][0]
    
            print(f"¿Eliminar '{nombre_ejercicio}' de todas las semanas? (s/n)")
            confirmacion = input().lower()
            while confirmacion not in ["s", "n"]:
                print("Opcion no valida.")
                confirmacion = input().lower()
    
            if confirmacion == "s":
                cursor.execute("""
                    DELETE FROM ejercicios 
                    WHERE nombre = ? AND sesion_id IN (
                    SELECT s.id FROM sesiones s
                    JOIN semanas sm ON s.semana_id = sm.id
                    WHERE sm.rutina_id = ? AND s.numero = ?
                    )
                    """, (nombre_ejercicio, id_rutina, numero_sesion))
                conexion.commit()
                print("Ejercicio eliminado de todas las semanas.")
                input("Presiona Enter para continuar...")
            elif confirmacion == "n":
                print("Eliminacion cancelada.")
                input("Presiona Enter para continuar...")
    conexion.close()

#editar ejercicio
def editar_ejercicio():
    """Edita un ejercicio de una rutina seleccionada."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("SELECT id, nombre FROM rutinas WHERE atleta_id = ?", (id_atleta,))
    rutinas = cursor.fetchall()
    
    if not rutinas:
        print("Aun no hay rutinas registradas.")
    else:
        print("Selecciona una rutina: ")
        for rutina in rutinas:
            print(f"{rutina[0]}. {rutina[1]}")
        
        print ("0. Volver al menu principal")
        
        id_rutina = input("ID de la rutina: ")
        while not id_rutina.isdigit() or (int(id_rutina) not in [r[0] for r in rutinas] and id_rutina != "0"):
            print("ID no valido.")
            id_rutina = input("ID de la rutina: ")
        
        
        if id_rutina == "0":
            conexion.close()
            return
        
        id_rutina = int(id_rutina)
        
        cursor.execute("""
            SELECT DISTINCT s.numero 
            FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ?
            ORDER BY s.numero
            """, (id_rutina,))
        sesiones = cursor.fetchall()

        print("Selecciona el dia/sesion:")
        for sesion in sesiones:
            print(f"- {sesion[0]}")
        print("0. Volver")

        numero_sesion = input("Numero de sesion: ")
        valores_validos = [s[0] for s in sesiones]
        while numero_sesion not in valores_validos and numero_sesion != "0":
            print("Sesion no valida.")
            numero_sesion = input("Numero de sesion: ")

        if numero_sesion == "0":
            conexion.close()
            return
        
        cursor.execute("""
            SELECT DISTINCT nombre, tipo FROM ejercicios e
            JOIN sesiones s ON e.sesion_id = s.id
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))
        ejercicios = cursor.fetchall()

        if not ejercicios:
            print("No hay ejercicios en esta sesion.")
        else:
            print("Ejercicios:")
            for i, ej in enumerate(ejercicios, 1):
                print(f"{i}. {ej[0]} [{ej[1]}]")
            print("0. Volver")

            opcion = input("Numero del ejercicio a editar: ")
            valores_ej = [str(i) for i in range(1, len(ejercicios) + 1)]
            while opcion not in valores_ej and opcion != "0":
                print("Opcion no valida.")
                opcion = input("Numero del ejercicio a editar: ")

            if opcion == "0":
                conexion.close()
                return

            nombre_ejercicio = ejercicios[int(opcion) - 1][0]
            tipo_ejercicio = ejercicios[int(opcion) - 1][1]
            
            cursor.execute("""
            SELECT sm.numero, e.id FROM ejercicios e
            JOIN sesiones s ON e.sesion_id = s.id
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ? AND e.nombre = ? AND e.tipo = ?
            ORDER BY sm.numero
            """, (id_rutina, numero_sesion, nombre_ejercicio, tipo_ejercicio))
            
            semanas_ejercicio = cursor.fetchall()
            
            for semana in semanas_ejercicio:
                print(f"{semana[0]}. Semana {semana[0]}")
            print("0. Volver")
                
            numero_semana = input("Selecciona la semana a editar: ")
            valores_sem = [str(s[0]) for s in semanas_ejercicio]
            while numero_semana not in valores_sem and numero_semana != "0":
                print("Opcion no valida.")
                numero_semana = input("Selecciona la semana a editar: ")
                
            if numero_semana == "0":
                conexion.close()
                return

            id_ejercicio = [s[1] for s in semanas_ejercicio if str(s[0]) == numero_semana][0]

            cursor.execute("SELECT nombre, series, repeticiones, peso, rpe, rir FROM ejercicios WHERE id = ?", (id_ejercicio,))
            datos = cursor.fetchone()
            print(f"Datos actuales:")
            print(f"Nombre: {datos[0]} [{tipo_ejercicio}]| Series: {datos[1]} | Reps: {datos[2]} | Peso: {datos[3]} | RPE: {datos[4]} | RIR: {datos[5]}")
            
            nuevo_nombre = input(f"Nombre (Enter para mantener '{datos[0]}'): ")
            if nuevo_nombre == "":
                nuevo_nombre = datos[0]
                
            nuevo_series = input(f"Series (Enter para mantener '{datos[1]}'): ")
            if nuevo_series != "":
                while not es_valido_rango(nuevo_series):
                    print("Series no validas.")
                    nuevo_series = input(f"Series (Enter para mantener '{datos[1]}'): ")
            else:
                nuevo_series = datos[1]   
            
            nuevo_repes = input(f"Repeticiones (Enter para mantener '{datos[2]}'): ")
            if nuevo_repes != "":
                while not es_valido_rango(nuevo_repes):
                    print("Repeticiones no validas.")
                    nuevo_repes = input(f"Repeticiones (Enter para mantener '{datos[2]}'): ")
            else:
                nuevo_repes = datos[2] 
            
            nuevo_peso = input(f"Peso (Enter para mantener '{datos[3]}'): ")
            if nuevo_peso != "":
                while not es_valido_peso(nuevo_peso):
                    print("Peso no valido.")
                    nuevo_peso = input(f"Peso (Enter para mantener '{datos[3]}'): ")
            else:
                nuevo_peso = datos[3] 
            
            nuevo_rpe = input(f"RPE (Enter para mantener '{datos[4]}'): ")
            if nuevo_rpe != "":
                while not es_valido_rpe(nuevo_rpe):
                    print("RPE no valido.")
                    nuevo_rpe = input(f"RPE (Enter para mantener '{datos[4]}'): ")
            else:
                nuevo_rpe = datos[4] 
                
            nuevo_rir = input(f"RIR (Enter para mantener '{datos[5]}'): ")
            if nuevo_rir != "":
                while not es_valido_rir(nuevo_rir):
                    print("RIR no valido.")
                    nuevo_rir = input(f"RPE (Enter para mantener '{datos[5]}'): ")
            else:
                nuevo_rir = datos[5] 
                
            print("Estas seguro que quieres editar? [s/n]")
            confirmacion = input().lower()
            while confirmacion not in ["s", "n"]:
                    print("Opcion no valida.")
                    confirmacion = input().lower()
                    
            if confirmacion == "s":
                cursor.execute("UPDATE ejercicios SET nombre=?, series=?, repeticiones=?, peso=?, rpe=?, rir=? WHERE id=?",
                (nuevo_nombre, nuevo_series, nuevo_repes, nuevo_peso, nuevo_rpe, nuevo_rir, id_ejercicio))
                conexion.commit()
                print("Ejercicio editado con exito.")
                input("Presiona Enter para continuar...")
            elif confirmacion == "n":
                print("Edicion cancelada.")
                input("Presiona Enter para continuar...")
       
    conexion.close()
    
#obtener ejercicios de una sesion
def obtener_ejercicios_sesion_ui(id_rutina, numero_sesion):
    """obtiene los ejercicios de una rutina."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT DISTINCT nombre, tipo FROM ejercicios e
        JOIN sesiones s ON e.sesion_id = s.id
        JOIN semanas sm ON s.semana_id = sm.id
        WHERE sm.rutina_id = ? AND s.numero = ?
        """, (id_rutina, numero_sesion))
    
    ejercicios = cursor.fetchall()
    conexion.close()
    return ejercicios

#agregar ejercicio ui
def agregar_ejercicio_ui(id_rutina, numero_sesion, nombre, series, reps, peso, rpe, rir, tipo):
    """Agrega un ejercicio desde la interfaz gráfica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
            SELECT s.id FROM sesiones s
            JOIN semanas sm ON s.semana_id = sm.id
            WHERE sm.rutina_id = ? AND s.numero = ?
            """, (id_rutina, numero_sesion))

    sesiones_destino = cursor.fetchall()

    for sesion in sesiones_destino:
         cursor.execute("INSERT INTO ejercicios (sesion_id, nombre, series, repeticiones, peso, rpe, rir, tipo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (sesion[0], nombre, series, reps, peso, rpe, rir, tipo))
        
    conexion.commit()
    conexion.close()
    
#eliminar ejercicio ui
def eliminar_ejercicio_ui(nombre, id_rutina, numero_sesion):
    """Elimina un ejercicio desde la interfaz gráfica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        DELETE FROM ejercicios 
        WHERE nombre = ? AND sesion_id IN (
        SELECT s.id FROM sesiones s
        JOIN semanas sm ON s.semana_id = sm.id
        WHERE sm.rutina_id = ? AND s.numero = ?
        )
        """, (nombre, id_rutina, numero_sesion))
    
    conexion.commit()
    conexion.close()
    
#Editar ui
def editar_ejercicio_ui(id_rutina, numero_sesion, numero_semana, nombre, tipo, nuevo_nombre, nuevas_series, nuevas_reps, nuevo_peso, nuevo_rpe, nuevo_rir):  
    """Edita un ejercicio desde la interfaz gráfica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
    SELECT e.id FROM ejercicios e
    JOIN sesiones s ON e.sesion_id = s.id
    JOIN semanas sm ON s.semana_id = sm.id
    WHERE sm.rutina_id = ? AND s.numero = ? AND sm.numero = ? AND e.nombre = ? AND e.tipo = ?
        """, (id_rutina, numero_sesion, numero_semana, nombre, tipo))
    
    ejercicio = cursor.fetchone()
    id_ejercicio = ejercicio[0]
    
    cursor.execute("UPDATE ejercicios SET nombre=?, series=?, repeticiones=?, peso=?, rpe=?, rir=? WHERE id=?",
            (nuevo_nombre, nuevas_series, nuevas_reps, nuevo_peso, nuevo_rpe, nuevo_rir, id_ejercicio))
    conexion.commit()
    conexion.close()

#obtener ejercicio de semana especifica
def obtener_ejercicio_semana_ui(id_rutina, numero_sesion, numero_semana, nombre):
    """Obtiene los datos de un ejercicio en una semana específica"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    cursor.execute("""
        SELECT e.nombre, e.series, e.repeticiones, e.peso, e.rpe, e.rir, e.tipo
        FROM ejercicios e
        JOIN sesiones s ON e.sesion_id = s.id
        JOIN semanas sm ON s.semana_id = sm.id
        WHERE sm.rutina_id = ? AND s.numero = ? AND sm.numero = ? AND e.nombre = ?
    """, (id_rutina, numero_sesion, numero_semana, nombre))
    
    ejercicios = cursor.fetchall()
    conexion.close()
    return ejercicios


class Prescripcion(NamedTuple):
    tipo: str
    series: str
    repeticiones: str
    peso: str
    rpe: str
    rir: str

    def validada(self):
        if not es_valido_rango(self.series, ordenado=True):
            raise ValueError("Ingresá una cantidad de series o un rango ascendente, por ejemplo 3-4.")
        if not es_valido_rango(self.repeticiones, ordenado=True):
            raise ValueError("Ingresá repeticiones o un rango ascendente, por ejemplo 6-8.")
        peso, rpe, rir = (v.strip().replace(",", ".") or "-" for v in (self.peso, self.rpe, self.rir))
        if not es_valido_peso(peso):
            raise ValueError("El peso debe ser positivo. Podés usar un rango como 60-65.")
        if not es_valido_rpe(rpe):
            raise ValueError("Ingresá un RPE de 0 a 10, un rango o un ajuste porcentual.")
        if not es_valido_rir(rir):
            raise ValueError("El RIR debe ser un entero desde 0 o un rango ascendente.")
        return Prescripcion(self.tipo, self.series.strip(), self.repeticiones.strip(), peso, rpe, rir)


class EjercicioSesion(NamedTuple):
    id: int
    nombre: str
    carga: Prescripcion


def sesiones_de_semana(rutina_id, numero_semana):
    """El ID de inserción conserva la posición de cada día de descanso."""
    with closing(get_db_connection()) as db:
        return db.execute("""
            SELECT s.id, s.numero FROM sesiones s
            JOIN semanas sm ON sm.id = s.semana_id
            WHERE sm.rutina_id = ? AND sm.numero = ?
            ORDER BY s.id
        """, (rutina_id, numero_semana)).fetchall()


def ejercicios_de_sesion(sesion_id):
    with closing(get_db_connection()) as db:
        filas = db.execute("""
            SELECT id, nombre, COALESCE(tipo, 'normal'), series, repeticiones, peso, rpe, rir
            FROM ejercicios WHERE sesion_id = ? ORDER BY id
        """, (sesion_id,))
        return [EjercicioSesion(f[0], f[1], Prescripcion(*f[2:])) for f in filas]


def agregar_prescripciones(sesion_id, nombre, prescripciones, todas_las_semanas=False):
    """Guarda todas las variantes y semanas como una única operación."""
    nombre = nombre.strip()
    if not nombre or not prescripciones:
        raise ValueError("Ingresá el nombre y la prescripción del ejercicio.")
    cargas = [p.validada() for p in prescripciones]
    with closing(get_db_connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        sesion = db.execute("""
            SELECT s.numero, sm.rutina_id FROM sesiones s
            JOIN semanas sm ON sm.id = s.semana_id WHERE s.id = ?
        """, (sesion_id,)).fetchone()
        if sesion is None or sesion[0] == "REST":
            raise ValueError("Elegí una sesión de entrenamiento.")
        destinos = [(sesion_id,)]
        if todas_las_semanas:
            destinos = db.execute("""
                SELECT s.id FROM sesiones s JOIN semanas sm ON sm.id = s.semana_id
                WHERE s.numero = ? AND sm.rutina_id = ?
            """, sesion).fetchall()
        db.executemany("""
            INSERT INTO ejercicios (sesion_id, nombre, tipo, series, repeticiones, peso, rpe, rir)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, ((destino, nombre, *p) for (destino,) in destinos for p in cargas))


def actualizar_prescripcion(ejercicio_id, nombre, prescripcion):
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("Ingresá el nombre del ejercicio.")
    datos = prescripcion.validada()
    with closing(get_db_connection()) as db, db:
        fila = db.execute("""
            UPDATE ejercicios SET nombre = ?, tipo = ?, series = ?, repeticiones = ?,
                                  peso = ?, rpe = ?, rir = ?
            WHERE id = ?
        """, (nombre, *datos, ejercicio_id))
        if not fila.rowcount:
            raise ValueError("Este ejercicio ya no existe.")


def eliminar_prescripcion(ejercicio_id, todas_las_semanas=False):
    """Por defecto elimina una fila; en todo el bloque exige el mismo nombre, tipo y sesión."""
    with closing(get_db_connection()) as db, db:
        if todas_las_semanas:
            db.execute("""
                DELETE FROM ejercicios WHERE id IN (
                    SELECT e.id FROM ejercicios e
                    JOIN sesiones s ON s.id = e.sesion_id
                    JOIN semanas sm ON sm.id = s.semana_id
                    JOIN ejercicios original ON original.id = ?
                    JOIN sesiones origen ON origen.id = original.sesion_id
                    JOIN semanas semana_origen ON semana_origen.id = origen.semana_id
                    WHERE sm.rutina_id = semana_origen.rutina_id AND s.numero = origen.numero
                    AND (sm.id != semana_origen.id OR e.id = original.id)
                    AND e.nombre = original.nombre
                    AND COALESCE(e.tipo, 'normal') = COALESCE(original.tipo, 'normal')
                )
            """, (ejercicio_id,))
        else:
            db.execute("DELETE FROM ejercicios WHERE id = ?", (ejercicio_id,))
