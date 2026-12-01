import csv
from datetime import date, timedelta
import os
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from models.atleta import obtener_atletas
from models.progreso import (
    editar_progreso_ui, eliminar_progreso_ui, fecha_registro,
    puntos_grafica, registrar_progreso_ui, ver_progreso_ui,
)
from ui.tema import (
    ACENTO, BORDE, FONDO, PANEL, PELIGRO, SECUNDARIO, TEXTO,
    boton, etiqueta, titulo, ventana,
)
from utils.validaciones import es_valido_rpe


PERIODOS = {"Todo el historial": None, "Últimos 30 días": 30, "Últimos 90 días": 90}


def filtrar_registros(registros, busqueda, dias=None, hoy=None):
    hoy = hoy or date.today()
    inicio = hoy - timedelta(days=dias - 1) if dias else None
    busqueda = busqueda.strip().casefold()
    visibles = []
    for registro in registros:
        if busqueda not in registro[1].casefold():
            continue
        if inicio:
            fecha = fecha_registro(registro[7])
            if fecha is None or not inicio <= fecha <= hoy:
                continue
        visibles.append(registro)
    return visibles


def guardar_csv(ruta, atleta, registros):
    ruta = Path(ruta)
    if ruta.suffix.lower() != ".csv":
        raise ValueError("Elegí un archivo con extensión .csv.")

    def celda(valor):
        texto = str(valor) if valor is not None else ""
        if texto.endswith("%") and es_valido_rpe(texto):
            return texto
        if texto.lstrip().startswith(("=", "+", "@", "-")) and texto != "-":
            return "'" + texto
        return texto

    temporal = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8-sig", newline="", dir=ruta.parent,
                                suffix=".csv", delete=False) as archivo:
            temporal = archivo.name
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(("Atleta", "Fecha", "Ejercicio", "Peso (kg)", "PR",
                               "1RM (kg)", "RPE", "RIR", "Notas"))
            for _, ejercicio, peso, pr, rm1, rpe, rir, fecha, notas in registros:
                escritor.writerow(celda(v) for v in (atleta, fecha, ejercicio, peso, pr,
                                                       rm1, rpe, rir, notas))
        os.replace(temporal, ruta)
    finally:
        if temporal:
            Path(temporal).unlink(missing_ok=True)


def _selector(parent, valores, comando, **opciones):
    return ctk.CTkOptionMenu(parent, values=valores, command=comando, fg_color=PANEL,
                             text_color=TEXTO, button_color=BORDE, button_hover_color=ACENTO,
                             dropdown_fg_color=PANEL, dropdown_text_color=TEXTO,
                             dynamic_resizing=False, **opciones)


def _peso(valor):
    return "—" if valor in ("-", "", None) else str(valor).replace(".", ",")


def formulario(parent, atleta, al_guardar, registro=None):
    id_atleta, nombre = atleta
    accion = "Editar registro" if registro else "Nuevo registro"
    popup = ventana(parent, accion, 490, 580)
    popup.grid_columnconfigure(0, weight=1)
    popup.grid_rowconfigure(0, weight=1)
    contenido = ctk.CTkScrollableFrame(popup, fg_color="transparent")
    contenido.grid(row=0, column=0, sticky="nsew", padx=12, pady=(12, 0))
    for col in (0, 1):
        contenido.grid_columnconfigure(col, weight=1, uniform="campos")
    titulo(contenido, accion).grid(row=0, column=0, columnspan=2, sticky="w", padx=8)
    etiqueta(contenido, nombre).grid(row=1, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 8))
    campos = {}

    def campo(clave, nombre_campo, pista, valor, fila, col=0, ancho=1):
        etiqueta(contenido, nombre_campo).grid(row=fila, column=col, columnspan=ancho,
                                               sticky="w", padx=8, pady=(5, 0))
        entrada = ctk.CTkEntry(contenido, height=33, placeholder_text=pista)
        entrada.grid(row=fila+1, column=col, columnspan=ancho, sticky="ew", padx=8)
        if valor not in ("-", "", None):
            entrada.insert(0, valor)
        campos[clave] = entrada

    valores = registro[1:] if registro else ("", "", "", "", "", "", date.today().strftime("%d/%m/%Y"), "")
    campo("ejercicio", "Ejercicio", "Ej. Sentadilla", valores[0], 2, ancho=2)
    campo("fecha", "Fecha", "DD/MM/AAAA", valores[6], 4)
    campo("pr", "PR · repeticiones", "Ej. 5 o 3-5", valores[2], 4, 1)
    campo("peso", "Peso (kg)", "Ej. 82,5", valores[1], 6)
    campo("rm1", "1RM (kg)", "Opcional", valores[3], 6, 1)
    campo("rpe", "RPE", "0 a 10", valores[4], 8)
    campo("rir", "RIR", "Repeticiones en reserva", valores[5], 8, 1)
    etiqueta(contenido, "Notas").grid(row=10, column=0, sticky="w", padx=8, pady=(5, 0))
    notas = ctk.CTkTextbox(contenido, height=65, border_width=1, border_color=BORDE)
    notas.grid(row=11, column=0, columnspan=2, sticky="ew", padx=8, pady=(0, 5))
    if valores[7] not in ("", "-", None):
        notas.insert("1.0", valores[7])
    pie = ctk.CTkFrame(popup, fg_color="transparent")
    pie.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 16))
    error = ctk.CTkLabel(pie, text="", text_color=PELIGRO, wraplength=410,
                         justify="left", anchor="w")
    error.pack(fill="x")

    def guardar():
        datos = [campos[k].get() for k in ("ejercicio", "peso", "pr", "rm1", "rpe", "rir", "fecha")]
        datos.append(notas.get("1.0", "end-1c"))
        try:
            if registro:
                editar_progreso_ui(registro[0], id_atleta, *datos)
                identificador = registro[0]
            else:
                identificador = registrar_progreso_ui(id_atleta, *datos)
        except ValueError as exc:
            error.configure(text=str(exc))
            return
        except sqlite3.Error:
            error.configure(text="No se pudo guardar el registro. Probá de nuevo.")
            return
        popup.destroy()
        al_guardar(identificador)

    boton(pie, "Guardar", guardar).pack(side="right")
    boton(pie, "Cancelar", popup.destroy, "secundario").pack(side="right", padx=8)
    popup.after_idle(campos["ejercicio"].focus_set)


def grafica(parent, registros, ejercicio_inicial=None):
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.dates import AutoDateLocator, DateFormatter
    from matplotlib.figure import Figure

    nombres = {}
    for registro in registros:
        nombre = registro[1].strip()
        nombres.setdefault(nombre.casefold(), nombre)
    if not nombres:
        return
    ejercicios = sorted(nombres.values(), key=str.casefold)
    popup = ventana(parent, "Evolución por ejercicio", 680, 490)
    cab = ctk.CTkFrame(popup, fg_color="transparent")
    cab.pack(fill="x", padx=20, pady=(16, 6))
    titulo(cab, "Evolución por ejercicio").pack(anchor="w")
    controles = ctk.CTkFrame(cab, fg_color="transparent")
    controles.pack(fill="x", pady=(8, 0))
    selector = _selector(controles, ejercicios, lambda _: dibujar(), width=220)
    selector.pack(side="left", fill="x", expand=True)
    selector.set(nombres.get((ejercicio_inicial or "").strip().casefold(), ejercicios[0]))
    metrica = _selector(controles, ["Peso", "1RM"], lambda _: dibujar(), width=86)
    metrica.pack(side="right", padx=(8, 0))
    if not puntos_grafica(registros, selector.get(), "Peso")[0]:
        metrica.set("1RM")
    oscuro = int(ctk.get_appearance_mode() == "Dark")
    figura = Figure(figsize=(6, 3.2), dpi=100, layout="constrained", facecolor=FONDO[oscuro])
    eje = figura.subplots()
    canvas = FigureCanvasTkAgg(figura, master=popup)
    pie = ctk.CTkFrame(popup, fg_color="transparent")
    pie.pack(side="bottom", fill="x", padx=18, pady=12)
    boton(pie, "Cerrar", popup.destroy, "secundario", width=78).pack(side="right")
    estado = etiqueta(pie, "")
    estado.configure(wraplength=410, anchor="w", justify="left")
    estado.pack(fill="x", expand=True, padx=(0, 8))
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=12)

    def dibujar():
        puntos, omitidos = puntos_grafica(registros, selector.get(), metrica.get())
        eje.clear()
        eje.set_facecolor(FONDO[oscuro])
        if puntos:
            eje.set_axis_on()
            fechas, valores = zip(*puntos)
            eje.plot(fechas, valores, marker="o", color=ACENTO[oscuro], linewidth=2.3)
            if fechas[0] == fechas[-1]:
                eje.set_xticks([fechas[0]], [fechas[0].strftime("%d/%m/%Y")])
            else:
                loc = AutoDateLocator(minticks=2, maxticks=6)
                eje.xaxis.set_major_locator(loc)
                eje.xaxis.set_major_formatter(DateFormatter("%d/%m/%y"))
            eje.set_ylabel(f"{metrica.get()} (kg)", color=TEXTO[oscuro])
            eje.tick_params(colors=SECUNDARIO[oscuro])
            eje.xaxis.get_offset_text().set_color(SECUNDARIO[oscuro])
            for borde in eje.spines.values():
                borde.set_visible(False)
            eje.grid(axis="y", color=BORDE[oscuro])
            eje.set_axisbelow(True)
        else:
            eje.set_axis_off()
            eje.text(0.5, 0.5, "Sin mediciones puntuales para esta métrica.",
                     transform=eje.transAxes, ha="center", va="center", color=TEXTO[oscuro])
        mensaje = f"Mediciones graficadas: {len(puntos)}."
        if omitidos:
            mensaje += f" Sin fecha válida o carga puntual: {omitidos}."
        estado.configure(text=mensaje)
        canvas.draw_idle()

    dibujar()


class VistaProgreso(ctk.CTkFrame):
    def __init__(self, parent, atleta_id):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self.atletas = {f"{nombre} · #{aid}": (aid, nombre) for aid, nombre in obtener_atletas()}
        self.registros = []
        self.visibles = []
        self.por_id = {}
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew")
        titulo(cab, "Progreso").pack(side="left")
        self.nuevo = boton(cab, "Nuevo registro", self.nuevo_registro)
        self.nuevo.pack(side="right")

        filtros = ctk.CTkFrame(self, fg_color=PANEL)
        filtros.grid(row=1, column=0, sticky="ew", pady=(14, 14))
        filtros.grid_columnconfigure(0, weight=1)
        filtros.grid_columnconfigure(1, weight=1)
        for col, texto in enumerate(("Atleta", "Buscar ejercicio", "Período")):
            etiqueta(filtros, texto).grid(row=0, column=col, sticky="w", padx=(12, 0), pady=(8, 0))
        self.selector = _selector(filtros, list(self.atletas) or ["Sin atletas"],
                                  lambda _: self.recargar(), width=110)
        self.selector.grid(row=1, column=0, sticky="ew", padx=(12, 0), pady=(2, 12))
        actual = next((k for k, atleta in self.atletas.items() if atleta[0] == atleta_id), None)
        if actual:
            self.selector.set(actual)
        self.buscar = ctk.StringVar(master=self, value="")
        self.entrada = ctk.CTkEntry(filtros, textvariable=self.buscar, width=100)
        self.entrada.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=(2, 12))
        self.periodo = _selector(filtros, list(PERIODOS), lambda _: self.refrescar(), width=140)
        self.periodo.grid(row=1, column=2, sticky="ew", padx=12, pady=(2, 12))

        herramientas = ctk.CTkFrame(self, fg_color="transparent")
        herramientas.grid(row=2, column=0, sticky="ew", pady=(0, 7))
        self.conteo = ctk.CTkLabel(herramientas, text="", text_color=TEXTO,
                                    font=("Segoe UI", 16, "bold"))
        self.conteo.pack(side="left")
        self.csv = boton(herramientas, "Exportar CSV", self.exportar, "secundario", width=110)
        self.csv.pack(side="right")
        self.graf = boton(herramientas, "Ver gráfica", self.abrir_grafica, "secundario", width=100)
        self.graf.pack(side="right", padx=6)

        marco = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0)
        marco.grid(row=3, column=0, sticky="nsew")
        marco.grid_columnconfigure(0, weight=1)
        marco.grid_rowconfigure(0, weight=1)
        estilo = ttk.Style(self)
        oscuro = int(ctk.get_appearance_mode() == "Dark")
        # Un layout nativo sin el fondo blanco fijo del tema Vista de Windows.
        if "Gym.Treeview.field" not in estilo.element_names():
            estilo.element_create("Gym.Treeview.field", "from", "clam", "Treeview.field")
        estilo.layout("Progreso.Treeview", [
            ("Gym.Treeview.field", {"sticky": "nswe", "children": [
                ("Treeview.padding", {"sticky": "nswe", "children": [
                    ("Treeview.treearea", {"sticky": "nswe"})]})]})])
        estilo.configure("Progreso.Treeview", font=("Segoe UI", 10), rowheight=34,
                         background=PANEL[oscuro], foreground=TEXTO[oscuro],
                         fieldbackground=PANEL[oscuro], borderwidth=0)
        estilo.map("Progreso.Treeview", background=[("selected", ACENTO[oscuro])],
                   foreground=[("selected", "#ffffff")])
        columnas = (("fecha", "Fecha", 88), ("ejercicio", "Ejercicio", 140),
                    ("peso", "Peso (kg)", 74), ("rm1", "1RM (kg)", 74),
                    ("pr", "PR", 62), ("rpe", "RPE", 54), ("rir", "RIR", 48))
        self.tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas],
                                  show="headings", style="Progreso.Treeview", selectmode="browse")
        for clave, nombre, ancho in columnas:
            ancla = "w" if clave in ("ejercicio", "fecha") else "center"
            self.tabla.heading(clave, text=nombre, anchor=ancla)
            self.tabla.column(clave, width=ancho, minwidth=ancho, anchor=ancla, stretch=clave == "ejercicio")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        for orientacion, comando, fila, col, sticky in (
            ("vertical", self.tabla.yview, 0, 1, "ns"),
            ("horizontal", self.tabla.xview, 1, 0, "ew"),
        ):
            barra = ctk.CTkScrollbar(marco, orientation=orientacion, command=comando)
            barra.grid(row=fila, column=col, sticky=sticky)
            self.tabla.configure(**{"yscrollcommand" if col else "xscrollcommand": barra.set})
        self.vacio = ctk.CTkLabel(marco, text="", fg_color=PANEL, text_color=SECUNDARIO,
                                  justify="center", wraplength=400)
        self.tabla.bind("<<TreeviewSelect>>", lambda _: self.mostrar_seleccion())
        self.tabla.bind("<Double-1>", self.doble_clic)
        self.tabla.bind("<Return>", lambda _: self.editar())
        pie = ctk.CTkFrame(self, fg_color="transparent")
        pie.grid(row=4, column=0, sticky="ew", pady=(8, 0))
        self.borrar = boton(pie, "Eliminar", self.eliminar, "peligro", width=82)
        self.borrar.pack(side="right")
        self.edicion = boton(pie, "Editar", self.editar, "secundario", width=72)
        self.edicion.pack(side="right", padx=(4, 6))
        self.nota = etiqueta(pie, "")
        self.nota.configure(anchor="w", justify="left")
        self.nota.pack(side="left", fill="x", expand=True)
        self.traza = self.buscar.trace_add("write", lambda *_: self.refrescar())
        if not self.atletas:
            self.selector.configure(state="disabled")
            self.nuevo.configure(state="disabled")
        self.recargar()

    def atleta(self):
        return self.atletas.get(self.selector.get())

    def destroy(self):
        self.buscar.trace_remove("write", self.traza)
        super().destroy()

    def recargar(self, seleccionar=None):
        atleta = self.atleta()
        self.registros = ver_progreso_ui(atleta[0]) if atleta else []
        self.refrescar(seleccionar)
        if seleccionar is not None and str(seleccionar) not in self.por_id:
            self.nota.configure(text="Registro guardado. Los filtros actuales lo ocultan.")

    def refrescar(self, seleccionar=None):
        self.visibles = filtrar_registros(self.registros, self.buscar.get(),
                                          PERIODOS[self.periodo.get()])
        self.por_id = {str(r[0]): r for r in self.visibles}
        self.tabla.delete(*self.tabla.get_children())
        for registro in self.visibles:
            ident, ej, peso, pr, rm1, rpe, rir, fecha, _ = registro
            self.tabla.insert("", "end", iid=str(ident),
                              values=(fecha or "—", ej, _peso(peso), _peso(rm1), _peso(pr), _peso(rpe), _peso(rir)))
        n = len(self.visibles)
        self.conteo.configure(text=f"{n} {'registro' if n == 1 else 'registros'}")
        for control in (self.csv, self.graf):
            control.configure(state="normal" if n else "disabled")
        if not n:
            if not self.atletas:
                mensaje = "Agregá un atleta en Atletas para registrar su progreso."
            elif not self.registros:
                mensaje = "Este atleta todavía no tiene registros.\nUsá «Nuevo registro» para cargar el primero."
            else:
                mensaje = "Ningún registro coincide con los filtros."
            self.vacio.configure(text=mensaje)
            self.vacio.place(relx=0.5, rely=0.55, anchor="center")
            self.vacio.lift()
        else:
            self.vacio.place_forget()
        if str(seleccionar) in self.por_id:
            clave = str(seleccionar)
            self.tabla.selection_set(clave)
            self.tabla.focus(clave)
            self.tabla.see(clave)
        self.mostrar_seleccion()

    def seleccionado(self):
        claves = self.tabla.selection()
        return self.por_id.get(claves[0]) if claves else None

    def mostrar_seleccion(self):
        r = self.seleccionado()
        for control in (self.edicion, self.borrar):
            control.configure(state="normal" if r else "disabled")
        if r and r[8] not in ("-", "", None):
            nota = " ".join(r[8].split())
            nota = nota[:57].rstrip() + "…" if len(nota) > 60 else nota
        else:
            nota = "Sin notas" if r else ""
        self.nota.configure(text=nota)

    def nuevo_registro(self):
        if self.atleta():
            formulario(self, self.atleta(), self.recargar)

    def editar(self):
        registro = self.seleccionado()
        if registro:
            formulario(self, self.atleta(), self.recargar, registro)

    def doble_clic(self, evento):
        fila = self.tabla.identify_row(evento.y)
        if fila:
            self.tabla.selection_set(fila)
            self.editar()

    def eliminar(self):
        registro = self.seleccionado()
        if registro and messagebox.askyesno("Eliminar registro",
                f"¿Eliminar el registro de {registro[1]} del {registro[7]} para {self.atleta()[1]}?",
                parent=self, icon="warning", default="no"):
            try:
                eliminar_progreso_ui(registro[0])
            except sqlite3.Error:
                messagebox.showerror("Eliminar registro", "No se pudo eliminar el registro.", parent=self)
            self.recargar()

    def abrir_grafica(self):
        registro = self.seleccionado()
        grafica(self, self.visibles, registro[1] if registro else None)

    def exportar(self):
        if not self.visibles:
            return
        ruta = filedialog.asksaveasfilename(parent=self, title="Exportar historial filtrado",
                    initialfile=f"progreso-atleta-{self.atleta()[0]}.csv", defaultextension=".csv",
                    filetypes=[("Archivo CSV", "*.csv")])
        if ruta:
            try:
                guardar_csv(ruta, self.atleta()[1], self.visibles)
            except (OSError, ValueError) as exc:
                messagebox.showerror("Exportar historial", str(exc), parent=self)
                return
            messagebox.showinfo("Exportar historial",
                                f"Registros exportados: {len(self.visibles)}.\n{ruta}", parent=self)


def mostrar_progreso(parent, atleta_id=None):
    vista = VistaProgreso(parent, atleta_id)
    vista.pack(fill="both", expand=True, padx=24, pady=(22, 20))
    return vista
