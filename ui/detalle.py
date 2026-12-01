import sqlite3

import customtkinter as ctk

from models.ejercicio import (
    Prescripcion, actualizar_prescripcion, agregar_prescripciones, ejercicios_de_sesion,
    eliminar_prescripcion, sesiones_de_semana,
)
from models.rutina import obtener_semanas_rutina
from ui.tema import ACENTO, ACENTO_HOVER, BORDE, FONDO, PANEL, PELIGRO, SECUNDARIO, TEXTO
from ui.tema import boton, etiqueta, titulo, ventana


TIPOS = {"normal": "Normal", "top_set": "Top set", "back_off": "Back off"}
MODALIDADES = {
    "Normal": ("normal",), "Top set": ("top_set",), "Back off": ("back_off",),
    "Top set + back off": ("top_set", "back_off"),
}


def _selector(parent, valores, command, ancho=145):
    return ctk.CTkOptionMenu(
        parent, values=valores, command=command, width=ancho, height=34,
        fg_color=PANEL, text_color=TEXTO, button_color=BORDE, button_hover_color=ACENTO_HOVER,
        dynamic_resizing=False,
    )


def _error_de_escritura(error):
    if isinstance(error, sqlite3.Error):
        return "No se pudo guardar el cambio. Cerrá otras instancias del gestor y volvé a intentar."
    return str(error)


def _formulario(parent, sesion, semana, actualizar, ejercicio=None):
    titulo_modal = "Editar ejercicio" if ejercicio else "Agregar ejercicio"
    dialogo = ventana(parent, titulo_modal, 640, 570)
    formulario = ctk.CTkScrollableFrame(dialogo, fg_color=FONDO)
    formulario.pack(fill="both", expand=True)
    cuerpo = ctk.CTkFrame(formulario, fg_color="transparent")
    cuerpo.pack(fill="x", padx=18, pady=(12, 6))
    titulo(cuerpo, titulo_modal).pack(anchor="w")
    etiqueta(cuerpo, f"Semana {semana}  ·  Sesión {sesion[1]}").pack(anchor="w", pady=(0, 14))
    etiqueta(cuerpo, "Nombre del ejercicio").pack(anchor="w")
    nombre = ctk.CTkEntry(cuerpo, height=36, placeholder_text="Por ejemplo, sentadilla")
    nombre.pack(fill="x", pady=(1, 10))
    if ejercicio:
        nombre.insert(0, ejercicio.nombre)

    campos_por_tipo = {}
    secciones = {}
    presente = (ejercicio.carga.tipo,) if ejercicio else MODALIDADES["Normal"]

    def cambiar_modalidad(opcion):
        nonlocal presente
        presente = MODALIDADES[opcion]
        for panel in secciones.values():
            panel.pack_forget()
        for tipo in presente:
            secciones[tipo].pack(fill="x", pady=(0, 8))

    if not ejercicio:
        etiqueta(cuerpo, "Tipo de serie").pack(anchor="w")
        _selector(cuerpo, list(MODALIDADES), cambiar_modalidad, 190).pack(anchor="w", pady=(1, 12))
    contenedor = ctk.CTkFrame(cuerpo, fg_color="transparent")
    contenedor.pack(fill="x")
    for tipo in (presente if ejercicio else TIPOS):
        panel = ctk.CTkFrame(contenedor, fg_color=PANEL)
        secciones[tipo] = panel
        ctk.CTkLabel(panel, text=TIPOS.get(tipo, tipo), text_color=TEXTO,
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=12, pady=(7, 0))
        campos = ctk.CTkFrame(panel, fg_color="transparent")
        campos.pack(fill="x", padx=8, pady=(0, 12))
        nombres = ("Series", "Repeticiones", "Peso (kg)", "RPE", "RIR")
        ejemplos = ("3", "6-8", "60-65", "7-8", "2")
        entradas = []
        for col, (nombre_campo, ejemplo) in enumerate(zip(nombres, ejemplos)):
            campos.grid_columnconfigure(col, weight=1, uniform="prescripcion")
            etiqueta(campos, nombre_campo).grid(row=0, column=col, sticky="w", padx=4)
            entrada = ctk.CTkEntry(campos, width=55, placeholder_text=ejemplo)
            entrada.grid(row=1, column=col, padx=4, sticky="ew")
            if ejercicio:
                entrada.insert(0, ejercicio.carga[col + 1] or "")
            elif tipo == "top_set" and col == 0:
                entrada.insert(0, "1")
            entradas.append(entrada)
        campos_por_tipo[tipo] = entradas
    secciones[presente[0]].pack(fill="x", pady=(0, 8))
    etiqueta(cuerpo, "Peso, RPE y RIR son opcionales.").pack(anchor="w")

    repetir = ctk.BooleanVar(master=dialogo, value=not ejercicio)
    if not ejercicio:
        ctk.CTkCheckBox(
            cuerpo, text=f"Repetir en la sesión {sesion[1]} de todas las semanas",
            variable=repetir, fg_color=ACENTO, hover_color=ACENTO_HOVER, text_color=TEXTO,
        ).pack(anchor="w", pady=(14, 4))

    pie = ctk.CTkFrame(dialogo, fg_color=PANEL, corner_radius=0)
    pie.pack(fill="x")
    error = ctk.CTkLabel(pie, text="", text_color=PELIGRO, height=0, wraplength=530)
    error.pack(anchor="w", padx=20)

    def guardar():
        try:
            cargas = []
            for tipo in presente:
                valores = [entrada.get() for entrada in campos_por_tipo[tipo]]
                cargas.append(Prescripcion(tipo, *valores))
            if ejercicio:
                actualizar_prescripcion(ejercicio.id, nombre.get(), cargas[0])
            else:
                agregar_prescripciones(sesion[0], nombre.get(), cargas, repetir.get())
        except (ValueError, sqlite3.Error) as exc:
            error.configure(text=_error_de_escritura(exc))
            return
        dialogo.destroy()
        actualizar()

    boton(pie, "Guardar cambios" if ejercicio else "Agregar ejercicio", guardar).pack(
        side="right", padx=(6, 20), pady=(4, 12))
    boton(pie, "Cancelar", dialogo.destroy, estilo="secundario").pack(
        side="right", padx=4, pady=(4, 12))
    nombre.focus_set()


def _confirmar_eliminacion(parent, sesion, semana, ejercicio, actualizar):
    dialogo = ventana(parent, "Eliminar ejercicio", 470, 320)
    panel = ctk.CTkFrame(dialogo, fg_color="transparent")
    panel.pack(fill="both", expand=True, padx=20, pady=16)
    titulo(panel, "Eliminar ejercicio").pack(anchor="w")
    tipo = TIPOS.get(ejercicio.carga.tipo, ejercicio.carga.tipo)
    ctk.CTkLabel(panel, text=f"{ejercicio.nombre}  ·  {tipo}", text_color=TEXTO, wraplength=420,
                 anchor="w", justify="left", font=("Segoe UI", 17, "bold")).pack(fill="x", pady=(5, 6))
    etiqueta(panel, f"Se quitará de la semana {semana}, sesión {sesion[1]}.").pack(anchor="w")
    repetir = ctk.BooleanVar(master=dialogo, value=False)
    ctk.CTkCheckBox(panel, text="Quitar también todas las coincidencias de esta\nvariante en la misma sesión de otras semanas",
                    variable=repetir, text_color=TEXTO, fg_color=ACENTO, hover_color=ACENTO_HOVER,
                    ).pack(anchor="w", pady=10)
    error = ctk.CTkLabel(panel, text="", text_color=PELIGRO, wraplength=398)
    error.pack(anchor="w")

    def confirmar():
        try:
            eliminar_prescripcion(ejercicio.id, repetir.get())
        except sqlite3.Error as exc:
            error.configure(text=_error_de_escritura(exc))
            return
        dialogo.destroy()
        actualizar()

    acciones = ctk.CTkFrame(panel, fg_color="transparent")
    acciones.pack(side="bottom", fill="x")
    boton(acciones, "Eliminar", confirmar, estilo="peligro").pack(side="right")
    boton(acciones, "Cancelar", dialogo.destroy, estilo="secundario").pack(side="right", padx=8)


def abrir_detalle(parent, rutina_id, nombre_rutina, nombre_atleta):
    detalle = ventana(parent, nombre_rutina, 860, 625)
    cabecera = ctk.CTkFrame(detalle, fg_color=PANEL, corner_radius=0)
    cabecera.pack(fill="x")
    etiqueta(cabecera, nombre_atleta).pack(anchor="w", padx=22, pady=(12, 0))
    titulo(cabecera, nombre_rutina).pack(anchor="w", padx=22, pady=(0, 10))

    semanas = obtener_semanas_rutina(rutina_id)
    if not semanas:
        etiqueta(detalle, "Esta rutina todavía no tiene semanas.").pack(pady=30)
        boton(detalle, "Cerrar", detalle.destroy, estilo="secundario").pack()
        return detalle

    barra = ctk.CTkFrame(detalle, fg_color="transparent")
    barra.pack(fill="x", padx=22, pady=12)
    etiqueta(barra, "Semana").grid(row=0, column=0, sticky="w")
    etiqueta(barra, "Sesión").grid(row=0, column=1, sticky="w", padx=(12, 0))
    barra.grid_columnconfigure(2, weight=1)
    estado = ctk.CTkLabel(detalle, text="", anchor="w", text_color=SECUNDARIO)
    estado.pack(fill="x", padx=24)
    lista = ctk.CTkScrollableFrame(detalle, fg_color=FONDO, corner_radius=0)
    lista.pack(fill="both", expand=True, padx=14, pady=(0, 12))

    sesiones = {}

    def sesion_actual():
        return sesiones[selector_sesion.get()]

    def actualizar(_=None):
        for widget in lista.winfo_children():
            widget.destroy()
        if not sesiones:
            estado.configure(text="Esta semana no tiene sesiones.")
            agregar.configure(state="disabled")
            return
        sesion = sesion_actual()
        semana = selector_semana.get()
        descanso = sesion[1] == "REST"
        registros = ejercicios_de_sesion(sesion[0])
        agregar.configure(state="disabled" if descanso else "normal")
        if descanso:
            estado.configure(text="Día de descanso")
        else:
            cantidad = len(registros)
            estado.configure(text=f"{cantidad} {'ejercicio' if cantidad == 1 else 'ejercicios'} en esta sesión")
        if not registros:
            panel = ctk.CTkFrame(lista, fg_color=PANEL)
            panel.pack(fill="x", padx=4, pady=3)
            mensaje = "Descanso programado" if descanso else "Todavía no hay ejercicios en esta sesión"
            ctk.CTkLabel(panel, text=mensaje, font=("Segoe UI", 18, "bold"),
                         text_color=TEXTO).pack(padx=12, pady=26)
            return
        for registro in registros:
            fila = ctk.CTkFrame(lista, fg_color=PANEL)
            fila.pack(fill="x", padx=4, pady=(2, 5))
            fila.grid_columnconfigure(0, weight=1)
            tipo = TIPOS.get(registro.carga.tipo, registro.carga.tipo)
            ctk.CTkLabel(fila, text=registro.nombre, text_color=TEXTO, anchor="w", justify="left",
                         wraplength=470, font=("Segoe UI", 17, "bold")).grid(
                             row=0, column=0, sticky="ew", padx=14, pady=(8, 0))
            _, series, reps, peso, rpe, rir = registro.carga
            datos = f"{tipo}   ·   {series or '—'} × {reps or '—'}"
            if peso and peso != "-":
                datos += f"   ·   {str(peso).replace('.', ',')} kg"
            if rpe and rpe != "-":
                datos += f"   ·   RPE {rpe}"
            if rir and rir != "-":
                datos += f"   ·   RIR {rir}"
            etiqueta(fila, datos).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 7))
            boton(fila, "Editar", lambda r=registro: _formulario(
                detalle, sesion, semana, actualizar, r), estilo="secundario", width=68,
            ).grid(row=0, column=1, rowspan=2, padx=5)
            boton(fila, "Quitar", lambda r=registro: _confirmar_eliminacion(
                detalle, sesion, semana, r, actualizar), estilo="secundario", width=68,
            ).grid(row=0, column=2, rowspan=2, padx=(0, 12))

    def cambiar_semana(numero):
        anterior = selector_sesion.get()
        sesiones.clear()
        for sesion in sesiones_de_semana(rutina_id, numero):
            texto = "Descanso" if sesion[1] == "REST" else f"Sesión {sesion[1]}"
            if texto in sesiones:
                texto += f" (#{sesion[0]})"
            sesiones[texto] = sesion
        opciones = list(sesiones) or ["Sin sesiones"]
        selector_sesion.configure(values=opciones, state="normal" if sesiones else "disabled")
        selector_sesion.set(anterior if anterior in opciones else opciones[0])
        actualizar()

    selector_semana = _selector(barra, [str(n) for n in semanas], cambiar_semana, 90)
    selector_semana.grid(row=1, column=0, sticky="w")
    selector_sesion = _selector(barra, ["Sin sesiones"], actualizar)
    selector_sesion.grid(row=1, column=1, sticky="w", padx=(12, 0))
    agregar = boton(barra, "Agregar ejercicio", lambda: _formulario(
        detalle, sesion_actual(), selector_semana.get(), actualizar))
    agregar.grid(row=1, column=3, sticky="e")
    pie = ctk.CTkFrame(detalle, fg_color=PANEL, corner_radius=0)
    pie.pack(fill="x")
    boton(pie, "Cerrar", detalle.destroy, estilo="secundario").pack(side="right", padx=20, pady=8)
    cambiar_semana(selector_semana.get())
    return detalle
