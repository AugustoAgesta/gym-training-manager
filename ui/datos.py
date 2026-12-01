import sqlite3
from tkinter import filedialog, messagebox

import customtkinter as ctk

from database.conexion import get_ruta_bd
from database.respaldo import asignar_registro, registros_sin_atleta, respaldar
from models.atleta import obtener_atletas
from ui.tema import BORDE, PANEL, SECUNDARIO, TEXTO, boton, etiqueta, titulo, ventana


def mostrar_datos(parent):
    vista = ctk.CTkScrollableFrame(parent, fg_color="transparent")
    vista.pack(fill="both", expand=True, padx=(18, 6), pady=16)
    titulo(vista, "Datos y respaldos").pack(anchor="w", pady=(0, 12))
    copia = ctk.CTkFrame(vista, fg_color=PANEL)
    copia.pack(fill="x", padx=(0, 10))
    ctk.CTkLabel(copia, text="Copia de seguridad", text_color=TEXTO, font=("Segoe UI", 19, "bold")
                 ).pack(anchor="w", padx=18, pady=(12, 2))
    etiqueta(copia, "Guardá atletas, rutinas y registros en un único archivo SQLite.").pack(anchor="w", padx=18)
    ruta = ctk.CTkLabel(copia, text="Base en uso   " + str(get_ruta_bd()), text_color=SECUNDARIO,
                        wraplength=680, justify="left", anchor="w", font=("Segoe UI", 12))
    ruta.pack(fill="x", padx=18, pady=(0, 6))

    def guardar():
        carpeta = filedialog.askdirectory(parent=parent.winfo_toplevel(), title="Elegí una carpeta para la copia")
        if carpeta:
            try:
                destino = respaldar(carpeta)
            except (OSError, sqlite3.Error) as error:
                messagebox.showerror("Copia de seguridad", f"No se pudo guardar la copia.\n\n{error}", parent=parent)
            else:
                messagebox.showinfo("Copia verificada", f"La copia se guardó en\n{destino}", parent=parent)

    boton(copia, "Guardar una copia…", guardar).pack(anchor="w", padx=18, pady=(2, 16))
    revision = ctk.CTkFrame(vista, fg_color=PANEL)
    revision.pack(fill="x", padx=(0, 10), pady=(14, 0))

    def elegir_atleta(registro):
        atletas = obtener_atletas()
        if not atletas:
            messagebox.showinfo("Asignar registro", "Primero creá un atleta desde Atletas.", parent=parent)
            return
        id_registro, id_anterior, ejercicio, fecha, peso = registro
        dialogo = ventana(parent, "Asignar registro", 460, 380)
        cuerpo = ctk.CTkFrame(dialogo, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=22, pady=18)
        titulo(cuerpo, "Asignar registro").pack(anchor="w")
        etiqueta(cuerpo, f"{ejercicio}  ·  {fecha or 'Sin fecha'}").pack(anchor="w")
        etiqueta(cuerpo, f"Atleta anterior #{id_anterior}  ·  Peso {peso or '—'}").pack(anchor="w")
        etiqueta(cuerpo, "Atleta que recibirá el registro").pack(anchor="w", pady=(12, 1))
        opciones = {f"{nombre} (#{i})": i for i, nombre in atletas}
        selector = ctk.CTkOptionMenu(cuerpo, values=list(opciones), width=280)
        selector.pack(anchor="w")
        selector.set("Elegí un atleta")
        aviso = etiqueta(cuerpo, "")
        aviso.pack(anchor="w")

        def confirmar():
            destino = selector.get()
            if destino not in opciones:
                aviso.configure(text="Seleccioná el atleta que corresponde.")
                return
            if not messagebox.askyesno("Confirmar asignación",
                                       f"¿Agregar este registro de {ejercicio} al historial de {destino}?",
                                       parent=dialogo):
                return
            try:
                asignar_registro(id_registro, opciones[destino])
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("Asignar registro", str(error), parent=dialogo)
            dialogo.destroy()
            actualizar()

        boton(cuerpo, "Asignar al atleta", confirmar).pack(anchor="w", pady=4)
        boton(cuerpo, "Cancelar", dialogo.destroy, "secundario").pack(anchor="w")

    def actualizar():
        for widget in revision.winfo_children():
            widget.destroy()
        pendientes = registros_sin_atleta()
        ctk.CTkLabel(revision, text="Registros sin atleta", text_color=TEXTO, font=("Segoe UI", 19, "bold")
                     ).pack(anchor="w", padx=18, pady=(12, 2))
        mensaje = (f"Hay {len(pendientes)} pendientes. Asigná cada marca si reconocés a su atleta."
                   if pendientes else "Todos los registros de progreso tienen un atleta asignado.")
        etiqueta(revision, mensaje).pack(anchor="w", padx=18, pady=(0, 12))
        for registro in pendientes:
            _, anterior, ejercicio, fecha, peso = registro
            ctk.CTkFrame(revision, height=1, fg_color=BORDE).pack(fill="x", padx=18)
            fila = ctk.CTkFrame(revision, fg_color="transparent")
            fila.pack(fill="x", padx=18, pady=8)
            boton(fila, "Asignar…", lambda r=registro: elegir_atleta(r), "secundario",
                  width=92).pack(side="right")
            ctk.CTkLabel(fila, text=ejercicio, text_color=TEXTO, font=("Segoe UI", 15, "bold")
                         ).pack(anchor="w")
            etiqueta(fila, f"{fecha or 'Sin fecha'}  ·  Peso {peso or '—'}  ·  Atleta anterior #{anterior}"
                     ).pack(anchor="w")

    actualizar()
    etiqueta(vista, "Power Wolf  ·  Gestor de entrenamientos de Augusto Agesta").pack(anchor="w", pady=14)
