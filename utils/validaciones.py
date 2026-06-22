#repes validas
def es_valido_rango(valor):
    """
    Valida que el valor sea un numero entero positivo o un rango
    valido de separado por un guion, ej: 6-8
    """
    partes = valor.split("-")
    if len(partes) == 1:
        return partes[0].isdigit() and int(partes[0]) > 0
    elif len(partes) == 2:
        return (partes[0].isdigit() and partes[1].isdigit() and int(partes[0]) > 0 and int(partes[1]) > 0)
    else:
        return False
    
#peso valido
def es_valido_peso(valor):
    """
    Valida que el valor sea un numero positivo o un rango de numeros positivos
    separados por un guion, ej: 70-75
    """
    
    if valor == "-":
        return True
    
    try:
        partes = valor.split("-")
        if len(partes) == 1:
            peso = float(partes[0])
            return peso > 0
        elif len(partes) == 2:
            peso1 = float(partes[0])   
            peso2 = float(partes[1])
            return peso1 > 0 and peso2 > 0
        else:
            return False
    except ValueError:
        return False
    
#RIR valido
def es_valido_rir(valor):
    """RIR valido si es numero entero positivo, rango ej 2-3, o "-" para vacio."""
    
    if valor == "-":
        return True
    
    partes = valor.split("-")
    
    if len(partes) == 1:
        return partes[0].isdigit() and int(partes[0]) >= 0
    elif len(partes) == 2:
        return partes[0].isdigit() and partes[1].isdigit() and int(partes[0]) >= 0 and int(partes[1]) >= 0
    
    return False
        
#RPE valido
def es_valido_rpe(valor):
    """RPE valido si es del 0 a 10, rango ej 7-8, porcentaje ej: 15% o -14%, - vacio"""
    
    if valor == "-":
        return True
    
    if valor.endswith("%"):
            valor1 = valor.replace("%", "")
            try:
                valor2 = float(valor1)
                return True
            except ValueError:
                return False
    
    try:
        partes = valor.split("-")
        if len(partes) == 1:
            rpe = float(partes[0])
            return(rpe >= 0 and rpe <= 10) 
        elif len(partes) == 2:
            rpe1 = float(partes[0])
            rpe2 = float(partes[1])
            return((rpe1 >= 0 and rpe1 <= 10) and (rpe2 >= 0 and rpe2 <= 10) )
    except ValueError:
        return False
    return False

#datos ejercicio
def cargar_ejercicio():
    """Carga los datos iguales de cada ejercicio"""
    series = input("Series (Permite rango ej 2-4), SI es top set se asignará valor 1: ")
    while not es_valido_rango(series):
        print("Numero de series invalido.")
        series = input("Series: ")
    repeticiones = input("Repeticiones (Permite rango ej 12-15): ")
    while not es_valido_rango(repeticiones):
        print("Numero de repes invalido.")
        repeticiones = input("Repeticiones: ")
    peso = input("Peso Kg (Permite rango ej 70-75): ")
    while not es_valido_peso(peso):
        print("Peso invalido.")
        peso = input("Peso Kg: ")
    rpe = input("RPE (- para vacio): ")
    while not es_valido_rpe(rpe):
        print("RPE no valido.")
        rpe = input("RPE : ")
    rir = input("RIR (- para vacio): ")
    while not es_valido_rir(rir):
        print("RIR no valido.")
        rir = input("RIR: ")
        
    return series, repeticiones, peso, rpe, rir
