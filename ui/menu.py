from models.rutina import crear_rutina, ver_rutinas, eliminar_rutina, editar_rutina
from models.ejercicio import agregar_ejercicio, ver_ejercicios, eliminar_ejercicio, editar_ejercicio
from models.atleta import registrar_atleta
from models.progreso import registrar_progreso, ver_progreso_atleta, eliminar_progreso, calculo_rm

#menu
def iniciar_menu():
    while True:
        print("=== Gestor de Gimnasio v0.1 ===")
        print("1. Crear rutina")
        print("2. Ver rutinas")
        print("3. Salir")
        print("4. Agregar ejercicio a rutina")
        print("5. Ver ejercicios de una rutina")
        print("6. Eliminar rutina")
        print("7. Eliminar ejercicio de una rutina")
        print("8. Editar rutina")
        print("9. Editar ejercicio de una rutina")
        print("10. Registrar atleta")
        print("11. Registrar progreso de un atleta.")
        print("12. Mostrar progreso de un atleta.")
        print("13. Eliminar un registro de progreso")
        print("14. Calculo estimado de RM.")
        
        opcion = input("Elige una opcion: ")
        
        while opcion not in ["1","2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14"]:
            print("Opcion no valida.")  
            opcion = input("Elige una opcion: ")
        
        if opcion == "1":
            crear_rutina()
        elif opcion == "2":
            ver_rutinas()
        elif opcion == "3":
            print("saliendo...")
            break
        elif opcion == "4":
            agregar_ejercicio()
        elif opcion == "5":
            ver_ejercicios()
        elif opcion == "6":
            eliminar_rutina()
        elif opcion == "7":
            eliminar_ejercicio()
        elif opcion == "8":
            editar_rutina()
        elif opcion == "9":
            editar_ejercicio()
        elif opcion == "10":
            registrar_atleta()
        elif opcion == "11":
            registrar_progreso()
        elif opcion == "12":
            ver_progreso_atleta()
        elif opcion == "13":
            eliminar_progreso()
        elif opcion == "14":
            calculo_rm()

        
