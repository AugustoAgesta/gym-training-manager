from contextlib import closing
from datetime import date, datetime
from math import isfinite

from database.conexion import get_db_connection
from utils.validaciones import es_valido_rango, es_valido_peso, es_valido_rir, es_valido_rpe
from models.atleta import seleccionar_atleta

#Registrar progreso
def registrar_progreso():
    """Agrega un un registro de progreso de un atleta."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    nombre = input("Ejercicio: ")
    peso = input("Peso kg: ")
    while not es_valido_peso(peso):
        print("Peso no valido.")
        peso = input("Peso kg: ")
    pr = input("Personal record (Repeticiones, se toman bloques como 3-3 (3 series de 3)): ")
    while not es_valido_rango(pr):
        print("PR no valido.")
        pr = input("Personal record (Repeticiones): ")
    rm = input("1RM: ")
    while not es_valido_peso(rm):
        print("Kg no validos.")
        rm = input("1RM (KG's): ")
    rpe = input("RPE, puede ser -: ")
    while not es_valido_rpe(rpe):
        print("RPE no valido.")
        rpe = input("RPE: ")
    rir = input("RIR, puede ser -:")
    while not es_valido_rir(rir):
        print("RIR no valido.")
        rir = input("RIR, puede ser -:")
    fecha = input("Fecha (DD/MM/AAAA): ")
    while fecha_registro(fecha) is None:
        print("Formato invalido. Usa DD/MM/AAAA.")
        fecha = input("Fecha (DD/MM/AAAA): ")
    notas = input("Notas (- para vacio):")
    
    print("Esta seguro que quiere registrar nuevo progreso? [s/n]")
    opcion = input().lower()
    while opcion not in ['s', 'n']:
        print("Opcion no valida.")
        opcion = input().lower()
    
    if opcion == 's':
        cursor.execute("INSERT INTO progreso (atleta_id, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas) VALUES (?,?,?,?,?,?,?,?,?)",
        (id_atleta, nombre, peso, pr, rm, rpe, rir, fecha, notas))
        conexion.commit()
        print("Se registro un nuevo registro de progreso")
        salida = input("Presiona Enter para continuar...")
    else:
        print("Registro cancelado")
        salida = input("Presiona Enter para continuar...")
    conexion.close()
    
#Progreso de atleta
def ver_progreso_atleta():
    """Muestra progreso de un atleta."""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("""SELECT ejercicio, peso, pr, rm1, rpe, rir, fecha, notas 
                   FROM progreso 
                   WHERE atleta_id = ? 
                   ORDER BY substr(fecha,7,4) || substr(fecha,4,2) || substr(fecha,1,2)""", 
                   (id_atleta,))
    
    registros = cursor.fetchall()
    
    if not registros:
        print("Aun no hay ningun registro para el atleta dado.")
    else:
        for progreso in registros:
            print(f"Nombre: {progreso[0]} | peso: {progreso[1]} | PR: {progreso[2]} | RM: {progreso[3]} | RPE: {progreso[4]} | RIR: {progreso[5]} | fecha: {progreso[6]} | notas: {progreso[7]}")
    
    conexion.close()
    salida = input("Presiona Enter para continuar...")
    
#Eliminar progreso
def eliminar_progreso():
    """Elimina el progreso de un atleta (1 de los tantos que puede haber)"""
    conexion = get_db_connection()
    cursor = conexion.cursor()
    
    id_atleta = seleccionar_atleta()
    
    cursor.execute("""SELECT id, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas 
                   FROM progreso 
                   WHERE atleta_id = ? 
                   ORDER BY substr(fecha,7,4) || substr(fecha,4,2) || substr(fecha,1,2)""", 
                   (id_atleta,))
    
    registros = cursor.fetchall()
    
    if not registros:
        print("Aun no hay ningun registro para el atleta dado.")
    else:
        for i, progreso in enumerate(registros, 1):
            print(f"{i} - Nombre: {progreso[1]} | peso: {progreso[2]} | PR: {progreso[3]} | RM: {progreso[4]} | RPE: {progreso[5]} | RIR: {progreso[6]} | fecha: {progreso[7]} | notas: {progreso[8]}")
            
        print("0. Volver")
        
        opcion = input("Numero del registro a eliminar: ")
        valores_re = [str(i) for i in range(1, len(registros) + 1)]
        while opcion not in valores_re and opcion != "0":
            print("Opcion no valida.")
            opcion = input("Numero del registro a eliminar: ")
        
        if opcion == "0":
            conexion.close()
            return
        
        id_registro = registros[int(opcion) - 1][0]
        
        print(f"¿Eliminar Registro? (s/n)")
        confirmacion = input().lower()
        while confirmacion not in ["s", "n"]:
            print("Opcion no valida.")
            confirmacion = input().lower()
        
        if confirmacion == "s":
            cursor.execute("DELETE FROM progreso WHERE id = ?", (id_registro,))
            conexion.commit()
            print("Registro eliminado.")
            input("Presiona Enter para continuar...")
        elif confirmacion == "n":
            print("Eliminacion cancelada.")
            input("Presiona Enter para continuar...")
    conexion.close()

#Calculo de 1rm
def calculo_rm():
    """Calcula 1RM ESTIMADO"""
    nombre = input("Nombre del ejercicio: ")
    peso = input("Ingrese peso levantado (Kg's): ")
    while numero_grafica(peso) is None:
        print("Ingresá una carga numérica positiva.")
        peso = input("Ingrese peso levantado (Kg's): ")
    
    repeticiones = input("Cuantas repeticiones hizo?: ")
    while not repeticiones.isdigit() or int(repeticiones) < 1:
        print("Cantidad de repeticiones no valida.")
        repeticiones = input("Cuantas repeticiones hizo?: ")
        
        
    print(f"Tu 1RM ESTIMADO en {nombre} es: {numero_grafica(peso) * (1 + int(repeticiones)/30):.2f} kg")
    input("Presiona Enter para continuar...")


def fecha_registro(valor):
    """Convierte el formato histórico DD/MM/AAAA, incluso con días sin cero inicial."""
    try:
        return datetime.strptime(valor, "%d/%m/%Y").date()
    except (ValueError, TypeError):
        return None


def numero_grafica(valor):
    """Una medición puntual positiva. Los rangos y campos sin dato no son puntos."""
    try:
        numero = float(str(valor).strip().replace(",", "."))
        return numero if isfinite(numero) and numero > 0 else None
    except ValueError:
        return None


def puntos_grafica(registros, ejercicio, metrica):
    indice = {"Peso": 2, "1RM": 4}[metrica]
    puntos = []
    omitidos = 0
    for registro in registros:
        if registro[1].strip().casefold() != ejercicio.strip().casefold():
            continue
        fecha = fecha_registro(registro[7])
        valor = numero_grafica(registro[indice])
        if fecha is None or valor is None:
            omitidos += 1
        else:
            puntos.append((fecha, registro[0], valor))
    puntos.sort()
    return [(fecha, valor) for fecha, _, valor in puntos], omitidos


def _datos_registro(ejercicio, peso, pr, rm1, rpe, rir, fecha, notas):
    ejercicio = ejercicio.strip()
    if not ejercicio:
        raise ValueError("Ingresá el nombre del ejercicio.")
    fecha = fecha_registro(fecha.strip())
    if fecha is None:
        raise ValueError("Ingresá una fecha válida en formato DD/MM/AAAA.")

    peso, pr, rm1, rpe, rir = [
        (valor or "").strip().replace(",", ".") or "-" for valor in (peso, pr, rm1, rpe, rir)
    ]
    for nombre, valor in (("peso", peso), ("1RM", rm1)):
        if not es_valido_peso(valor):
            raise ValueError(f"Revisá el {nombre}. Usá una carga positiva o un rango como 60-65.")
    # En el historial, 4-2 significa cuatro series de dos repeticiones.
    if pr != "-" and not es_valido_rango(pr):
        raise ValueError("En PR, ingresá repeticiones o series-repeticiones (por ejemplo, 4-2).")
    if not es_valido_rpe(rpe):
        raise ValueError("Usá un RPE de 0 a 10, un rango o un porcentaje.")
    if not es_valido_rir(rir):
        raise ValueError("Usá un RIR entero desde 0 o un rango.")
    notas = (notas or "").strip() or "-"
    if all(valor == "-" for valor in (peso, pr, rm1, rpe, rir, notas)):
        raise ValueError("Ingresá al menos una medición o una nota.")
    return ejercicio, peso, pr, rm1, rpe, rir, fecha.strftime("%d/%m/%Y"), notas


def registrar_progreso_ui(id_atleta, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas):
    datos = _datos_registro(ejercicio, peso, pr, rm1, rpe, rir, fecha, notas)
    with closing(get_db_connection()) as conexion, conexion:
        cursor = conexion.execute(
            """INSERT INTO progreso (atleta_id, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (id_atleta, *datos),
        )
        return cursor.lastrowid


def editar_progreso_ui(id_registro, id_atleta, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas):
    datos = _datos_registro(ejercicio, peso, pr, rm1, rpe, rir, fecha, notas)
    with closing(get_db_connection()) as conexion, conexion:
        cursor = conexion.execute(
            """UPDATE progreso SET ejercicio=?, peso=?, pr=?, rm1=?, rpe=?, rir=?, fecha=?, notas=?
               WHERE id=? AND atleta_id=?""",
            (*datos, id_registro, id_atleta),
        )
        if not cursor.rowcount:
            raise ValueError("El registro ya no está disponible.")


def ver_progreso_ui(id_atleta):
    with closing(get_db_connection()) as conexion:
        registros = conexion.execute(
            """SELECT id, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas
               FROM progreso WHERE atleta_id=?""", (id_atleta,),
        ).fetchall()
    # Los registros antiguos con fechas inválidas se pueden consultar y corregir.
    return sorted(registros, key=lambda r: (fecha_registro(r[7]) or date.min, r[0]), reverse=True)


def eliminar_progreso_ui(id_registro):
    with closing(get_db_connection()) as conexion, conexion:
        conexion.execute("DELETE FROM progreso WHERE id=?", (id_registro,))
    
