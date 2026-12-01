import math
import re


def _valores(valor, patron):
    partes = valor.strip().replace(",", ".").split("-")
    if len(partes) > 2 or not all(re.fullmatch(patron, p.strip()) for p in partes):
        return []
    numeros = [float(p) for p in partes]
    return numeros if all(math.isfinite(n) for n in numeros) else []


def es_valido_rango(valor, ordenado=False):
    """Entero positivo o par. En un PR, 5-3 puede significar cinco series de tres."""
    valores = _valores(valor, r"[0-9]+")
    return bool(valores and min(valores) > 0 and (not ordenado or valores[0] <= valores[-1]))


def es_valido_peso(valor):
    """Carga positiva, rango ascendente o guion para una carga sin especificar."""
    if valor.strip() == "-":
        return True
    valores = _valores(valor, r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")
    return bool(valores and 0 < valores[0] <= valores[-1])


def es_valido_rir(valor):
    """Repeticiones en reserva, como un entero, rango ascendente o guion."""
    if valor.strip() == "-":
        return True
    valores = _valores(valor, r"[0-9]+")
    return bool(valores and 0 <= valores[0] <= valores[-1])


def es_valido_rpe(valor):
    """RPE de 0 a 10, rango, ajuste porcentual con signo o guion."""
    valor = valor.strip().replace(",", ".")
    if valor == "-":
        return True
    decimal = r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
    if valor.endswith("%"):
        numero = valor[:-1]
        return bool(re.fullmatch(r"[+-]?" + decimal, numero) and math.isfinite(float(numero)))
    valores = _valores(valor, decimal)
    return bool(valores and 0 <= valores[0] <= valores[-1] <= 10)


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
