from datetime import date
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageOps

from models.panel import resumen_inicio
from ui.datos import mostrar_datos
from ui.detalle import abrir_detalle
from ui.plantel import mostrar_atletas, mostrar_rutinas
from ui.progreso import mostrar_progreso
from ui.tema import BORDE, FONDO, PANEL, SECUNDARIO, TEXTO, activar_teclado, aplicar_icono, boton


RECURSOS = Path(__file__).resolve().parents[1]
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
TINTA = "#173138"


class Gestor(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=FONDO)
        self.title("Power Wolf · Gestor de entrenamientos")
        escala = self._get_window_scaling()
        disponible_x = int(self.winfo_screenwidth() / escala) - 36
        disponible_y = int(self.winfo_screenheight() / escala) - 85
        self.geometry(f"{min(1100, disponible_x)}x{min(740, disponible_y)}")
        self.minsize(min(850, disponible_x), min(545, disponible_y))
        self.after(230, lambda: aplicar_icono(self))
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        nav = ctk.CTkFrame(self, fg_color=TINTA, corner_radius=0)
        nav.grid(row=0, column=0, sticky="ew")

        marca = ctk.CTkFrame(nav, fg_color="transparent")
        marca.pack(side="left", padx=(22, 28), pady=13)
        simbolo = ctk.CTkCanvas(marca, width=33, height=28, bg=TINTA, highlightthickness=0)
        simbolo.pack(side="left", padx=(0, 9))
        simbolo.create_line(1, 14, 32, 14, fill="#A4D9B7", width=3)
        for x, alto in ((5, 5), (10, 10), (23, 10), (28, 5)):
            simbolo.create_line(x, 14-alto, x, 14+alto, fill="#A4D9B7", width=3)
        ctk.CTkLabel(marca, text="Power Wolf", font=("Segoe UI", 22, "bold"),
                     text_color="white").pack(side="left")
        self.navegacion = {}
        for nombre in ("Inicio", "Atletas", "Rutinas", "Progreso", "Datos"):
            control = ctk.CTkButton(nav, text=nombre, width=84, height=33, corner_radius=6,
                                    font=("Segoe UI", 14, "bold"), fg_color="transparent",
                                    hover_color="#345057", text_color="#D7E5E2",
                                    command=lambda n=nombre: self.mostrar(n))
            activar_teclado(control).pack(side="left", padx=2)
            self.navegacion[nombre] = control
        self.contenido = None
        self.foto = None
        imagen = RECURSOS / "Fondo - copia.jpg"
        if imagen.is_file():
            with Image.open(imagen) as origen:
                recorte = ImageOps.fit(origen.convert("RGB"), (540, 320), centering=(0.5, 0.45))
            self.foto = ctk.CTkImage(light_image=recorte, dark_image=recorte, size=(270, 160))
        self.mostrar("Inicio")

    def mostrar(self, nombre, atleta_id=None):
        if self.contenido:
            self.contenido.destroy()
        self.contenido = ctk.CTkFrame(self, fg_color=FONDO, corner_radius=0)
        self.contenido.grid(row=1, column=0, sticky="nsew")
        for destino, control in self.navegacion.items():
            seleccionado = destino == nombre
            control.configure(fg_color="#D0E7D8" if seleccionado else "transparent",
                              hover_color="#BCDBCA" if seleccionado else "#345057",
                              text_color=TINTA if seleccionado else "#D7E5E2")
        if nombre == "Inicio":
            self.inicio()
        elif nombre == "Atletas":
            mostrar_atletas(self.contenido, lambda i: self.mostrar("Progreso", i),
                            lambda i: self.mostrar("Rutinas", i))
        elif nombre == "Rutinas":
            mostrar_rutinas(self.contenido, atleta_id)
        elif nombre == "Progreso":
            mostrar_progreso(self.contenido, atleta_id)
        else:
            mostrar_datos(self.contenido)

    def inicio(self):
        totales, rutinas, marcas = resumen_inicio()
        lienzo = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent", corner_radius=0)
        lienzo.pack(fill="both", expand=True, padx=(19, 6), pady=(14, 8))
        lienzo.grid_columnconfigure((0, 1), weight=1, uniform="listas")
        hoy = date.today()
        fecha = f"{DIAS[hoy.weekday()]} {hoy.day} de {MESES[hoy.month-1]} de {hoy.year}"
        cabecera = ctk.CTkFrame(lienzo, fg_color=TINTA, corner_radius=12)
        cabecera.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 8), pady=(0, 16))
        cabecera.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(cabecera, text=fecha, text_color="#B9DCCD", anchor="w",
                     font=("Segoe UI", 14)).grid(row=0, column=0, padx=22, pady=(18, 0), sticky="w")
        ctk.CTkLabel(cabecera, text="Panel de entrenamiento", text_color="white", anchor="w",
                     font=("Segoe UI", 30, "bold")).grid(row=1, column=0, padx=22, sticky="w")
        resumen = ctk.CTkFrame(cabecera, fg_color="transparent")
        resumen.grid(row=2, column=0, sticky="w", padx=22, pady=(6, 17))
        for i, (valor, texto) in enumerate(zip(totales, ("Atletas", "Rutinas", "Registros"))):
            ctk.CTkLabel(resumen, text=str(valor), text_color="white", height=22, anchor="w",
                         font=("Consolas", 24, "bold")).grid(row=0, column=i, sticky="w")
            ctk.CTkLabel(resumen, text=texto, text_color="#B9DCCD", height=18, anchor="w",
                         font=("Segoe UI", 13)).grid(row=1, column=i, padx=(0, 34), sticky="w")
        if self.foto:
            ctk.CTkLabel(cabecera, text="", image=self.foto).grid(row=0, column=1, rowspan=3,
                                                                 sticky="e", padx=(0, 12), pady=10)

        planes = self.lista_inicio(lienzo, 0, "Rutinas recientes", "Ver rutinas", "Rutinas")
        for rutina_id, nombre, atleta, semanas in rutinas:
            detalle = f"{atleta}  ·  {semanas} {'semana' if semanas == 1 else 'semanas'}"
            self.fila_inicio(planes, nombre, detalle,
                             lambda i=rutina_id, n=nombre, a=atleta: abrir_detalle(self, i, n, a))
        if not rutinas:
            self.vacio(planes, "Todavía no hay rutinas.", "Creá una rutina desde la ficha de un atleta.")
        ultimas = self.lista_inicio(lienzo, 1, "Últimos registros", "Ver progreso", "Progreso")
        for atleta_id, ejercicio, atleta, peso, fecha in marcas:
            carga = f"{str(peso).replace('.', ',')} kg" if peso and peso != "-" else "Sin peso"
            self.fila_inicio(ultimas, ejercicio, f"{atleta}  ·  {carga}  ·  {fecha or 'Sin fecha'}",
                             lambda i=atleta_id: self.mostrar("Progreso", i))
        if not marcas:
            self.vacio(ultimas, "Todavía no hay registros.", "Elegí un atleta en Progreso para cargar su primera marca.")
        if not totales[0]:
            boton(lienzo, "Registrar el primer atleta", lambda: self.mostrar("Atletas")).grid(
                row=2, column=0, sticky="w", pady=(8, 4))

    def lista_inicio(self, lienzo, columna, nombre, accion, destino):
        caja = ctk.CTkFrame(lienzo, fg_color=PANEL, corner_radius=10)
        caja.grid(row=1, column=columna, sticky="nsew", padx=(0, 8), pady=(0, 8))
        encabezado = ctk.CTkFrame(caja, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(13, 5))
        ctk.CTkLabel(encabezado, text=nombre, text_color=TEXTO, font=("Segoe UI", 19, "bold")).pack(side="left")
        boton(encabezado, accion, lambda: self.mostrar(destino), "secundario", width=88,
              height=28, font=("Segoe UI", 12, "bold")).pack(side="right")
        return caja

    @staticmethod
    def fila_inicio(parent, titulo, detalle, accion):
        ctk.CTkFrame(parent, height=1, corner_radius=0, fg_color=BORDE).pack(fill="x", padx=15)
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=15, pady=(5, 6))
        fila.grid_columnconfigure(0, weight=1)
        for i, (texto, color, fuente) in enumerate((
                (titulo, TEXTO, ("Segoe UI", 15, "bold")), (detalle, SECUNDARIO, ("Segoe UI", 12)))):
            label = ctk.CTkLabel(fila, text=texto, text_color=color, height=22,
                                 font=fuente, anchor="w", width=1)
            label.grid(row=i, column=0, sticky="ew")
        boton(fila, "Abrir", accion, "secundario", width=46, height=28,
              font=("Segoe UI", 12)).grid(row=0, column=1, rowspan=2, padx=(5, 0))

    @staticmethod
    def vacio(parent, titulo, detalle):
        ctk.CTkLabel(parent, text=titulo, text_color=TEXTO, font=("Segoe UI", 15, "bold"),
                     anchor="w").pack(fill="x", padx=16, pady=(12, 0))
        ctk.CTkLabel(parent, text=detalle, text_color=SECUNDARIO, anchor="w", justify="left",
                     wraplength=280).pack(fill="x", padx=16, pady=(0, 16))


def iniciar_app():
    ctk.set_default_color_theme("green")
    ctk.set_appearance_mode("system")
    Gestor().mainloop()
