import sqlite3
import unicodedata
from tkinter import messagebox

import customtkinter as ctk

from models.atleta import (
    crear_atleta_ui, editar_atleta_ui, eliminar_atleta_ui, obtener_atletas, obtener_plantel,
)
from models.rutina import (
    crear_rutina_ui, duplicar_rutina_ui, editar_rutina_ui, eliminar_rutina_por_id, obtener_catalogo_rutinas,
)
from ui.tema import ACENTO, ACENTO_HOVER, BORDE, PANEL, PELIGRO, TEXTO, boton, etiqueta, titulo, ventana


def _clave(texto):
    letras = unicodedata.normalize("NFD", texto.strip().casefold())
    return "".join(letra for letra in letras if not unicodedata.combining(letra))


def _cantidad(numero, singular, plural):
    return f"{numero} {singular if numero == 1 else plural}"


def _catalogo(parent, nombre, accion, abrir_formulario, buscar):
    cuerpo = ctk.CTkFrame(parent, fg_color="transparent")
    cuerpo.pack(expand=True, fill="both", padx=24, pady=(22, 20))
    cabecera = ctk.CTkFrame(cuerpo, fg_color="transparent")
    cabecera.pack(fill="x")
    titulo(cabecera, nombre).pack(side="left")
    principal = boton(cabecera, accion, abrir_formulario)
    principal.pack(side="right")
    filtros = ctk.CTkFrame(cuerpo, fg_color="transparent")
    filtros.pack(fill="x", pady=(18, 12))
    entrada = ctk.CTkEntry(filtros, placeholder_text=buscar, height=36)
    entrada.pack(side="left", fill="x", expand=True)
    lista = ctk.CTkScrollableFrame(cuerpo, fg_color=PANEL, corner_radius=12)
    lista.pack(fill="both", expand=True)
    return filtros, entrada, lista, principal


def _vaciar(lista):
    for widget in lista.winfo_children():
        widget.destroy()
    # Restablecer la vista tras un filtro también funciona al volver a una lista más larga.
    lista._parent_canvas.yview_moveto(0)


def _fila(lista, nombre, detalle, acciones):
    fila = ctk.CTkFrame(lista, fg_color="transparent")
    fila.pack(fill="x", padx=10, pady=(4, 0))
    fila.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(fila, text=nombre, text_color=TEXTO, font=("Segoe UI", 16, "bold"),
                 anchor="w", width=1).grid(row=0, column=0, sticky="ew", padx=(4, 6), pady=(6, 0))
    metadata = etiqueta(fila, detalle)
    metadata.configure(width=1)
    metadata.grid(row=1, column=0, sticky="ew", padx=(4, 6), pady=(0, 6))
    for columna, (texto, comando) in enumerate(acciones, 1):
        boton(fila, texto, comando, estilo="secundario", width=80).grid(
            row=0, column=columna, rowspan=2, padx=3)
    ctk.CTkFrame(lista, height=1, fg_color=BORDE, corner_radius=0).pack(fill="x", padx=14)


def _campo(parent, nombre, inicial=""):
    etiqueta(parent, nombre).pack(fill="x", pady=(8, 2))
    entrada = ctk.CTkEntry(parent, height=34)
    entrada.pack(fill="x")
    if inicial:
        entrada.insert(0, inicial)
    return entrada


def _selector(parent, opciones, seleccion, command=None):
    menu = ctk.CTkOptionMenu(parent, values=opciones, command=command, height=36,
                             fg_color=PANEL, text_color=TEXTO, button_color=ACENTO,
                             button_hover_color=ACENTO_HOVER, dynamic_resizing=False)
    menu.set(seleccion)
    return menu


def _formulario(parent, nombre, ancho, alto):
    dialogo = ventana(parent, nombre, ancho, alto)
    cuerpo = ctk.CTkFrame(dialogo, fg_color="transparent")
    cuerpo.pack(fill="both", expand=True, padx=20, pady=(16, 0))
    titulo(cuerpo, nombre).pack(anchor="w", pady=(0, 6))
    error = ctk.CTkLabel(dialogo, text="", text_color=PELIGRO, anchor="w", wraplength=ancho - 40)
    error.pack(fill="x", padx=20)
    pie = ctk.CTkFrame(dialogo, fg_color="transparent")
    pie.pack(fill="x", padx=20, pady=(0, 16))
    return dialogo, cuerpo, error, pie


def _guardar(dialogo, pie, error, escribir, actualizar, texto="Guardar"):
    def confirmar():
        try:
            resultado = escribir()
        except ValueError as exc:
            error.configure(text=str(exc))
            return
        except sqlite3.Error:
            error.configure(text="No se pudieron guardar los cambios. Volvé a intentar.")
            return
        dialogo.destroy()
        actualizar(resultado)

    boton(pie, texto, confirmar, width=100).pack(side="right")
    boton(pie, "Cancelar", dialogo.destroy, estilo="secundario", width=80).pack(side="right", padx=6)
    dialogo.bind("<Return>", lambda _evento: confirmar())


def _editar_nombre(parent, encabezado, etiqueta_nombre, inicial, escribir, actualizar,
                   eliminar=None, advertencia=""):
    dialogo, cuerpo, error, pie = _formulario(parent, encabezado, 440, 245)
    entrada = _campo(cuerpo, etiqueta_nombre, inicial)
    entrada.focus_set()
    if inicial:
        entrada.select_range(0, "end")
    if eliminar:
        def confirmar_borrado():
            if messagebox.askyesno("Confirmar eliminación", advertencia, parent=dialogo,
                                   default=messagebox.NO, icon=messagebox.WARNING):
                try:
                    eliminar()
                except sqlite3.Error:
                    error.configure(text="No se pudo eliminar. Volvé a intentar.")
                    return
                dialogo.destroy()
                actualizar()

        boton(pie, "Eliminar", confirmar_borrado, estilo="peligro", width=80).pack(side="left")
    _guardar(dialogo, pie, error, lambda: escribir(entrada.get()), lambda _resultado: actualizar())


def mostrar_atletas(parent, ver_progreso, ver_rutinas):
    atletas = []

    def nuevo():
        _editar_nombre(parent, "Nuevo atleta", "Nombre del atleta", "", crear_atleta_ui, actualizar)

    def editar(id_atleta, nombre):
        _editar_nombre(parent, "Editar atleta", "Nombre del atleta", nombre,
                       lambda valor: editar_atleta_ui(id_atleta, valor), actualizar,
                       lambda: eliminar_atleta_ui(id_atleta),
                       f"¿Eliminar a {nombre}? También se eliminarán sus rutinas y su historial de progreso.")

    _, entrada, lista, _ = _catalogo(parent, "Atletas", "Nuevo atleta", nuevo, "Buscar por nombre")

    def listar():
        _vaciar(lista)
        consulta = _clave(entrada.get())
        coincidencias = [a for a in atletas if consulta in _clave(a[1])]
        for id_atleta, nombre, rutinas, registros in coincidencias:
            detalle = f"{_cantidad(rutinas, 'rutina', 'rutinas')}   ·   {_cantidad(registros, 'registro', 'registros')}"
            _fila(lista, nombre, detalle, [
                ("Rutinas", lambda i=id_atleta: ver_rutinas(i)),
                ("Progreso", lambda i=id_atleta: ver_progreso(i)),
                ("Editar", lambda i=id_atleta, n=nombre: editar(i, n)),
            ])
        if not coincidencias:
            mensaje = "Ningún atleta coincide con la búsqueda." if atletas else "Agregá tu primer atleta para empezar."
            etiqueta(lista, mensaje).pack(anchor="w", padx=16, pady=20)

    def actualizar():
        atletas[:] = obtener_plantel()
        listar()

    entrada.bind("<KeyRelease>", lambda _evento: listar())
    actualizar()


def _opciones_atletas(atletas):
    # Un identificador estable distingue a dos atletas con el mismo nombre.
    return {f"{nombre}  ·  #{identificador}": identificador for identificador, nombre in atletas}


def _form_rutina(parent, atletas, atleta_id, actualizar, origen=None):
    if not atletas:
        messagebox.showinfo("Nueva rutina", "Primero agregá un atleta en la sección Atletas.", parent=parent)
        return
    opciones = _opciones_atletas(atletas)
    id_inicial = origen[2] if origen else atleta_id
    seleccionado = next((nombre for nombre, valor in opciones.items() if valor == id_inicial), next(iter(opciones)))
    titulo_form = "Duplicar rutina" if origen else "Nueva rutina"
    dialogo, cuerpo, error, pie = _formulario(parent, titulo_form, 480, 335 if origen else 452)
    etiqueta(cuerpo, "Atleta de destino" if origen else "Atleta").pack(fill="x", pady=(4, 2))
    selector = _selector(cuerpo, list(opciones), seleccionado)
    selector.pack(fill="x")
    nombre = _campo(cuerpo, "Nombre de la rutina", f"{origen[1]} (copia)" if origen else "")
    nombre.focus_set()
    if origen:
        def escribir():
            destino = opciones[selector.get()]
            duplicar_rutina_ui(origen[0], destino, nombre.get())
            return destino
    else:
        cantidades = ctk.CTkFrame(cuerpo, fg_color="transparent")
        cantidades.pack(fill="x")
        cantidades.grid_columnconfigure((0, 1), weight=1, uniform="cantidad")
        col_sem = ctk.CTkFrame(cantidades, fg_color="transparent")
        col_sem.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        col_ses = ctk.CTkFrame(cantidades, fg_color="transparent")
        col_ses.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        semanas = _campo(col_sem, "Semanas", "4")
        sesiones = _campo(col_ses, "Sesiones por semana", "3")
        descanso = _campo(cuerpo, "Descanso después de la sesión (opcional)")

        def escribir():
            campos = (semanas.get().strip(), sesiones.get().strip(), descanso.get().strip())
            if not campos[0].isdecimal() or not campos[1].isdecimal():
                raise ValueError("Usá números enteros para las semanas y sesiones.")
            if campos[2] and not campos[2].isdecimal():
                raise ValueError("Ingresá el número de sesión anterior al descanso.")
            destino = opciones[selector.get()]
            crear_rutina_ui(destino, nombre.get(), int(campos[0]), int(campos[1]),
                            bool(campos[2]), int(campos[2] or 0))
            return destino

    _guardar(dialogo, pie, error, escribir, actualizar,
             "Crear copia" if origen else "Crear rutina")


def mostrar_rutinas(parent, atleta_id=None):
    from ui.detalle import abrir_detalle

    atletas = obtener_atletas()
    opciones = {"Todos los atletas": None, **_opciones_atletas(atletas)}
    rutinas = []

    def nueva():
        _form_rutina(parent, atletas, opciones[selector.get()], mostrar_guardada)

    filtros, entrada, lista, crear = _catalogo(parent, "Rutinas", "Nueva rutina", nueva,
                                               "Buscar por rutina o atleta")
    inicial = next((texto for texto, valor in opciones.items() if valor == atleta_id), "Todos los atletas")
    selector = _selector(filtros, list(opciones), inicial, lambda _texto: listar())
    selector.pack(side="right", padx=(10, 0))
    if not atletas:
        crear.configure(state="disabled")

    def editar(rutina):
        identificador, nombre = rutina[:2]
        _editar_nombre(parent, "Editar rutina", "Nombre de la rutina", nombre,
                       lambda valor: editar_rutina_ui(identificador, valor), actualizar,
                       lambda: eliminar_rutina_por_id(identificador),
                       f"¿Eliminar «{nombre}» de {rutina[3]} junto con sus semanas, sesiones y ejercicios?")

    def listar():
        _vaciar(lista)
        id_elegido = opciones[selector.get()]
        consulta = _clave(entrada.get())
        coincidencias = [r for r in rutinas if (id_elegido is None or r[2] == id_elegido)
                         and (consulta in _clave(r[1]) or consulta in _clave(r[3]))]
        for rutina in coincidencias:
            identificador, nombre, _, atleta, semanas, sesiones = rutina
            detalle = f"{atleta}   ·   {_cantidad(semanas, 'semana', 'semanas')}   ·   {_cantidad(sesiones, 'sesión', 'sesiones')}"
            _fila(lista, nombre, detalle, [
                ("Abrir", lambda i=identificador, n=nombre, a=atleta: abrir_detalle(parent, i, n, a)),
                ("Duplicar", lambda r=rutina: _form_rutina(parent, atletas, r[2], mostrar_guardada, r)),
                ("Editar", lambda r=rutina: editar(r)),
            ])
        if not coincidencias:
            if not atletas:
                mensaje = "Agregá un atleta para crear su primera rutina."
            elif consulta:
                mensaje = "Ninguna rutina coincide con la búsqueda."
            else:
                mensaje = "Todavía no hay rutinas para esta selección."
            etiqueta(lista, mensaje).pack(anchor="w", padx=16, pady=20)

    def actualizar():
        rutinas[:] = obtener_catalogo_rutinas()
        listar()

    def mostrar_guardada(destino):
        if opciones[selector.get()] is not None:
            selector.set(next(nombre for nombre, valor in opciones.items() if valor == destino))
        entrada.delete(0, "end")
        actualizar()

    entrada.bind("<KeyRelease>", lambda _evento: listar())
    actualizar()
