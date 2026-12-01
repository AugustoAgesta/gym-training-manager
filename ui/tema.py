"""Colores y controles compartidos de la aplicación de escritorio."""
from pathlib import Path
import tkinter as tk

import customtkinter as ctk


FONDO = ("#EDF1EF", "#132127")
PANEL = ("#FFFFFF", "#1D2D33")
TEXTO = ("#132C33", "#EEF5F1")
SECUNDARIO = ("#49636A", "#AFC3C3")
ACENTO = ("#126E62", "#267C70")
ACENTO_HOVER = ("#09594F", "#19695E")
BORDE = ("#CAD7D3", "#395056")
PELIGRO = ("#A23633", "#AA453E")
ICONO = Path(__file__).resolve().parents[1] / "icono.ico"


def titulo(parent, text):
    return ctk.CTkLabel(parent, text=text, text_color=TEXTO, anchor="w",
                        font=("Segoe UI", 28, "bold"))


def etiqueta(parent, text):
    return ctk.CTkLabel(parent, text=text, text_color=SECUNDARIO, anchor="w",
                        font=("Segoe UI", 14))


def boton(parent, text, command, estilo="principal", **kwargs):
    colores = {
        "principal": (ACENTO, ACENTO_HOVER, "white"),
        "secundario": (("#E0EAE6", "#2C4146"), ("#CEDFD9", "#3C565C"), TEXTO),
        "peligro": (PELIGRO, ("#852C2A", "#8F332E"), "white"),
    }
    fondo, hover, texto = colores[estilo]
    opciones = dict(fg_color=fondo, hover_color=hover, text_color=texto,
                    font=("Segoe UI", 14, "bold"), height=36, corner_radius=7)
    opciones.update(kwargs)
    return activar_teclado(ctk.CTkButton(parent, text=text, command=command, **opciones))


def activar_teclado(control):
    """Da foco y activación nativos al botón compuesto de CustomTkinter."""
    entrar = control.register(lambda _ruta: int(control.cget("state") == "normal"))
    tk.Frame.configure(control, takefocus=entrar)
    tk.Misc.bind(control, "<FocusIn>",
                 lambda _: control.configure(border_width=2, border_color=("#448CC2", "#94CFF4")))
    tk.Misc.bind(control, "<FocusOut>", lambda _: control.configure(border_width=0))

    def pulsar(_evento):
        control.invoke()
        return "break"

    tk.Misc.bind(control, "<Return>", pulsar)
    tk.Misc.bind(control, "<space>", pulsar)
    return control


def aplicar_icono(win):
    if ICONO.is_file() and win.winfo_exists():
        try:
            win.iconbitmap(str(ICONO))
        except tk.TclError:
            pass  # Algunos gestores de ventanas no admiten .ico.


def ventana(parent, titulo, ancho, alto):
    anterior = parent.grab_current()
    owner = parent.winfo_toplevel()
    win = ctk.CTkToplevel(owner)
    win.title(titulo)
    win.transient(owner)
    win.configure(fg_color=FONDO)
    # CTk aplica su escala a geometry, Tk informa la pantalla en píxeles.
    escala = win._get_window_scaling()
    w = min(ancho, max(320, int(win.winfo_screenwidth() / escala) - 40))
    h = min(alto, max(320, int(win.winfo_screenheight() / escala) - 90))
    x = max(0, min(owner.winfo_rootx() + (owner.winfo_width() - int(w * escala)) // 2,
                   win.winfo_screenwidth() - int(w * escala)))
    y = max(0, min(owner.winfo_rooty() + (owner.winfo_height() - int(h * escala)) // 2,
                   win.winfo_screenheight() - int(h * escala) - 60))
    win.geometry(f"{w}x{h}+{x}+{y}")
    temporizador = win.after(250, lambda: aplicar_icono(win))
    win.grab_set()

    def devolver_control(event):
        if event.widget == win:
            win.after_cancel(temporizador)
            if anterior is not None and anterior.winfo_exists():
                anterior.grab_set()

    win.bind("<Destroy>", devolver_control, add="+")
    win.bind("<Escape>", lambda _event: win.destroy())
    return win
