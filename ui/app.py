import customtkinter as ctk
from models.rutina import obtener_rutinas, crear_rutina_ui, editar_rutina_ui, obtener_rutina_por_id, eliminar_rutina_por_id, obtener_rutina_completa, obtener_sesiones_rutina, obtener_semanas_rutina
from models.atleta import obtener_atletas, crear_atleta_ui, eliminar_atleta_ui
from models.ejercicio import agregar_ejercicio_ui, eliminar_ejercicio_ui, editar_ejercicio_ui, obtener_ejercicios_sesion_ui, obtener_ejercicio_semana_ui
from models.progreso import registrar_progreso_ui, ver_progreso_ui, eliminar_progreso_ui
from utils.validaciones import es_valido_rango, es_valido_peso, es_valido_rpe, es_valido_rir
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def iniciar_app():
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    
    app = ctk.CTk()
    app.title("Gestor de Entrenamientos")
    app.geometry("900x800")
    app.after(200, lambda: app.iconbitmap("icono.ico"))
   
    def aplicar_icono(ventana):
        ventana.after(200, lambda: ventana.iconbitmap("icono.ico"))
    
    def mostrar_frame(frame):
        frame.tkraise()
    
    # Frame principal
    frame_main = ctk.CTkFrame(app)
    frame_main.place(relwidth=1, relheight=1)
    
    imagen_original = Image.open("Fondo - copia.jpg")
    label_fondo = ctk.CTkLabel(frame_main, text="")
    label_fondo.place(x=0, y=0, relwidth=1, relheight=1)

    job_resize = {"id": None}

    def actualizar_fondo(event=None):
        ancho = frame_main.winfo_width()
        alto = frame_main.winfo_height()
        if ancho > 1 and alto > 1:
            img_redim = imagen_original.resize((ancho, alto)).copy()
            draw = ImageDraw.Draw(img_redim)
            
            try:
                fuente_titulo = ImageFont.truetype("arialbd.ttf", 28)
                fuente_nombre = ImageFont.truetype("arialbd.ttf", 16)
            except:
                fuente_titulo = ImageFont.load_default()
                fuente_nombre = ImageFont.load_default()
            
            texto = "Gestor de Entrenamientos"
            bbox = draw.textbbox((0, 0), texto, font=fuente_titulo)
            ancho_texto = bbox[2] - bbox[0]
            draw.text(((ancho - ancho_texto) / 2, 20), texto, font=fuente_titulo, fill="white")
            
            texto_nombre = "Augusto Agesta - 2026"
            bbox_n = draw.textbbox((0, 0), texto_nombre, font=fuente_nombre)
            ancho_n = bbox_n[2] - bbox_n[0]
            draw.text((ancho - ancho_n - 10, alto - 60), texto_nombre, font=fuente_nombre, fill="white")
            
            fondo_ctk = ctk.CTkImage(light_image=img_redim, dark_image=img_redim, size=(ancho, alto))
            label_fondo.configure(image=fondo_ctk)
            label_fondo.image = fondo_ctk

    def on_resize(event=None):
        if job_resize["id"] is not None:
            frame_main.after_cancel(job_resize["id"])
        job_resize["id"] = frame_main.after(150, actualizar_fondo)

    frame_main.bind("<Configure>", on_resize)
    frame_main.after(100, actualizar_fondo)
    
    btn_rutinas = ctk.CTkButton(frame_main, text="Gestionar rutinas", width=250, height=35, font=("Arial", 16, "bold"), fg_color="#B22222", hover_color="#8B1A1A",
                        command=lambda: [mostrar_frame(frame_rutinas), cargar_rutinas(), cargar_atletas()])
    btn_rutinas.pack(pady=(80, 10))

    def abrir_formulario_agregar(id_rutina, numero_sesion):
        ventana_ag = ctk.CTkToplevel(app)
        ventana_ag.transient(app)
        aplicar_icono(ventana_ag)
        ventana_ag.title("Agregar Ejercicio")
        ventana_ag.geometry("350x750")
        
        scroll_ag = ctk.CTkScrollableFrame(ventana_ag, width=340, height=570)
        scroll_ag.pack(fill="both", expand=True)

        ctk.CTkLabel(scroll_ag, text="Agregar Ejercicio", font=("Arial", 16, "bold")).pack(pady=10)
       
        ctk.CTkLabel(scroll_ag, text="Nombre del ejercicio:").pack()
        entry_nombre = ctk.CTkEntry(scroll_ag, width=200)
        entry_nombre.pack(pady=5)
        
        
        frame_topset = ctk.CTkFrame(scroll_ag, fg_color="transparent")
        frame_backoff = ctk.CTkFrame(scroll_ag, fg_color="transparent")
        frame_normal = ctk.CTkFrame(scroll_ag, fg_color="transparent")
        
        
        def toggle_topset():
            if switch_topset.get():
                frame_topset.pack(pady=5)
            else:
                frame_topset.pack_forget()
            # si ninguno está activo, mostrar normal
            if not switch_topset.get() and not switch_backoff.get():
                frame_normal.pack(pady=5)
            else:
                frame_normal.pack_forget()
        
        # Toggle back off
        def toggle_backoff():
            if switch_backoff.get():
                frame_backoff.pack(pady=5)
            else:
                frame_backoff.pack_forget()
            # si ninguno está activo, mostrar normal
            if not switch_backoff.get() and not switch_topset.get():
                frame_normal.pack(pady=5)
            else:
                frame_normal.pack_forget()
        
        #Toggle top set
        ctk.CTkLabel(scroll_ag, text="¿Tiene Top Set?").pack()
        switch_topset = ctk.CTkSwitch(scroll_ag, text="", command=toggle_topset)
        switch_topset.pack(pady=5)
        
        #Campos de top set 
        ctk.CTkLabel(frame_topset, text="Series (Top Set):").pack()
        entry_series_ts = ctk.CTkEntry(frame_topset, width=200)
        entry_series_ts.pack(pady=3)

        ctk.CTkLabel(frame_topset, text="Repeticiones (Top Set):").pack()
        entry_reps_ts = ctk.CTkEntry(frame_topset, width=200)
        entry_reps_ts.pack(pady=3)

        ctk.CTkLabel(frame_topset, text="Peso (Top Set):").pack()
        entry_peso_ts = ctk.CTkEntry(frame_topset, width=200)
        entry_peso_ts.pack(pady=3)

        ctk.CTkLabel(frame_topset, text="RPE (Top Set):").pack()
        entry_rpe_ts = ctk.CTkEntry(frame_topset, width=200)
        entry_rpe_ts.pack(pady=3)

        ctk.CTkLabel(frame_topset, text="RIR (Top Set):").pack()
        entry_rir_ts = ctk.CTkEntry(frame_topset, width=200)
        entry_rir_ts.pack(pady=3)

        
                
        ctk.CTkLabel(scroll_ag, text="¿Tiene Back Off?").pack()
        switch_backoff = ctk.CTkSwitch(scroll_ag, text="", command=toggle_backoff)
        switch_backoff.pack(pady=5)

        #Campos del top set dentro del frame
        ctk.CTkLabel(frame_backoff, text="Series (Backoff):").pack()
        entry_series_bo = ctk.CTkEntry(frame_backoff, width=200)
        entry_series_bo.pack(pady=3)

        ctk.CTkLabel(frame_backoff, text="Repeticiones (Backoff):").pack()
        entry_reps_bo = ctk.CTkEntry(frame_backoff, width=200)
        entry_reps_bo.pack(pady=3)

        ctk.CTkLabel(frame_backoff, text="Peso (Backoff):").pack()
        entry_peso_bo = ctk.CTkEntry(frame_backoff, width=200)
        entry_peso_bo.pack(pady=3)

        ctk.CTkLabel(frame_backoff, text="RPE (Backoff):").pack()
        entry_rpe_bo = ctk.CTkEntry(frame_backoff, width=200)
        entry_rpe_bo.pack(pady=3)

        ctk.CTkLabel(frame_backoff, text="RIR (Backoff):").pack()
        entry_rir_bo = ctk.CTkEntry(frame_backoff, width=200)
        entry_rir_bo.pack(pady=3)
        
        
        #Campos de top set 
        ctk.CTkLabel(frame_normal, text="Series (Normal):").pack()
        entry_series_n = ctk.CTkEntry(frame_normal, width=200)
        entry_series_n.pack(pady=3)

        ctk.CTkLabel(frame_normal, text="Repeticiones (Normal):").pack()
        entry_reps_n = ctk.CTkEntry(frame_normal, width=200)
        entry_reps_n.pack(pady=3)

        ctk.CTkLabel(frame_normal, text="Peso (Normal):").pack()
        entry_peso_n = ctk.CTkEntry(frame_normal, width=200)
        entry_peso_n.pack(pady=3)

        ctk.CTkLabel(frame_normal, text="RPE (Normal):").pack()
        entry_rpe_n = ctk.CTkEntry(frame_normal, width=200)
        entry_rpe_n.pack(pady=3)

        ctk.CTkLabel(frame_normal, text="RIR (Normal):").pack()
        entry_rir_n = ctk.CTkEntry(frame_normal, width=200)
        entry_rir_n.pack(pady=3)
        
        frame_normal.pack(pady=5)
        
        label_error = ctk.CTkLabel(scroll_ag, text="", font=("Arial", 16, "bold"), text_color="red")
        label_error.pack()

        def guardar():
            nombre = entry_nombre.get()
            if not nombre:
                label_error.configure(text="Ingresa un nombre.")
                return
            
            
            if switch_topset.get():
                if not es_valido_rango(entry_series_ts.get()) or \
                not es_valido_rango(entry_reps_ts.get()) or \
                not es_valido_peso(entry_peso_ts.get()) or \
                not es_valido_rpe(entry_rpe_ts.get()) or \
                not es_valido_rir(entry_rir_ts.get()):
                    label_error.configure(text="Datos de Top Set inválidos.")
                    return
                agregar_ejercicio_ui(id_rutina, numero_sesion, nombre,
                                    entry_series_ts.get(), entry_reps_ts.get(),
                                    entry_peso_ts.get(), entry_rpe_ts.get(),
                                    entry_rir_ts.get(), "top_set")
            
            if switch_backoff.get():
                if not es_valido_rango(entry_series_bo.get()) or \
                not es_valido_rango(entry_reps_bo.get()) or \
                not es_valido_peso(entry_peso_bo.get()) or \
                not es_valido_rpe(entry_rpe_bo.get()) or \
                not es_valido_rir(entry_rir_bo.get()):
                    label_error.configure(text="Datos de Back Off inválidos.")
                    return
                agregar_ejercicio_ui(id_rutina, numero_sesion, nombre,
                                    entry_series_bo.get(), entry_reps_bo.get(),
                                    entry_peso_bo.get(), entry_rpe_bo.get(),
                                    entry_rir_bo.get(), "back_off")
            
            if not switch_topset.get() and not switch_backoff.get():
                if not es_valido_rango(entry_series_n.get()) or \
                not es_valido_rango(entry_reps_n.get()) or \
                not es_valido_peso(entry_peso_n.get()) or \
                not es_valido_rpe(entry_rpe_n.get()) or \
                not es_valido_rir(entry_rir_n.get()):
                    label_error.configure(text="Datos inválidos.")
                    return
                agregar_ejercicio_ui(id_rutina, numero_sesion, nombre,
                                    entry_series_n.get(), entry_reps_n.get(),
                                    entry_peso_n.get(), entry_rpe_n.get(),
                                    entry_rir_n.get(), "normal")
            
            ventana_ag.destroy()

        ctk.CTkButton(scroll_ag, text="Guardar", fg_color="#B22222", hover_color="#8B1A1A", command=guardar).pack(pady=10)
        ctk.CTkButton(scroll_ag, text="Cancelar", fg_color="#B22222", hover_color="#8B1A1A", command=ventana_ag.destroy).pack(pady=5)   
        
    def abrir_formulario_eliminar(id_rutina, numero_sesion):
        ejercicios = obtener_ejercicios_sesion_ui(id_rutina, numero_sesion)
        
        ventana_el = ctk.CTkToplevel(app)
        ventana_el.transient(app)
        aplicar_icono(ventana_el)
        ventana_el.title("Eliminar Ejercicio")
        ventana_el.geometry("350x400")
        
        ctk.CTkLabel(ventana_el, text="Eliminar Ejercicio", font=("Arial", 16, "bold")).pack(pady=10)
        
        lista = ctk.CTkScrollableFrame(ventana_el, width=300, height=200)
        lista.pack(pady=5)
        
        ejercicio_seleccionado = {"nombre": None, "tipo": None}
        boton_seleccionado = {"btn": None}
        
        def seleccionar(ejercicio, btn):
            if boton_seleccionado["btn"] is not None:
                boton_seleccionado["btn"].configure(fg_color=("#B22222" "#8B1A1A"))
            ejercicio_seleccionado["nombre"] = ejercicio[0]
            ejercicio_seleccionado["tipo"] = ejercicio[1]
            btn.configure(fg_color="#889cac")
            boton_seleccionado["btn"] = btn
        
        for ej in ejercicios:
            btn = ctk.CTkButton(lista, text=f"{ej[0]} [{ej[1]}]", fg_color="#B22222", hover_color="#8B1A1A", width=280)
            btn.configure(command=lambda e=ej, b=btn: seleccionar(e, b))
            btn.pack(pady=5)
        
        label_error = ctk.CTkLabel(ventana_el, text="", text_color="red", font=("Arial", 14, "bold"))
        label_error.pack()
        
        def confirmar():
            if ejercicio_seleccionado["nombre"] is None:
                label_error.configure(text="Seleccioná un ejercicio.")
                return
            eliminar_ejercicio_ui(ejercicio_seleccionado["nombre"], id_rutina, numero_sesion)
            ventana_el.destroy()
        
        ctk.CTkButton(ventana_el, text="Confirmar", fg_color="#B22222", hover_color="#8B1A1A", command=confirmar).pack(pady=10)
        ctk.CTkButton(ventana_el, text="Cancelar", fg_color="#B22222", hover_color="#8B1A1A", command=ventana_el.destroy).pack(pady=5)     
        
        
    def abrir_formulario_editar(id_rutina, numero_sesion):
        ejercicios = obtener_ejercicios_sesion_ui(id_rutina, numero_sesion)
        semanas = obtener_semanas_rutina(id_rutina)
        
        ventana_ed = ctk.CTkToplevel(app)
        ventana_ed.transient(app)
        aplicar_icono(ventana_ed)
        ventana_ed.title("Editar Ejercicio")
        ventana_ed.geometry("350x600")
        
        scroll_ed = ctk.CTkScrollableFrame(ventana_ed, width=340, height=550)
        scroll_ed.pack(fill="both", expand=True)
        
        ctk.CTkLabel(scroll_ed, text="Editar Ejercicio", font=("Arial", 16, "bold")).pack(pady=10)
        
        #elegimos ejercicio
        ejercicio_seleccionado = {"nombre": None, "tipo": None}
        boton_seleccionado = {"btn": None}
        
        ctk.CTkLabel(scroll_ed, text="Seleccioná el ejercicio:").pack()
        lista = ctk.CTkScrollableFrame(scroll_ed, width=300, height=150)
        lista.pack(pady=5)
        
        def seleccionar(ejercicio, btn):
            if boton_seleccionado["btn"] is not None:
                boton_seleccionado["btn"].configure(fg_color=("#B22222", "#8B1A1A"))
            ejercicio_seleccionado["nombre"] = ejercicio[0]
            ejercicio_seleccionado["tipo"] = ejercicio[1]
            btn.configure(fg_color="#889cac")
            boton_seleccionado["btn"] = btn
        
        for ej in ejercicios:
            btn = ctk.CTkButton(lista, text=f"{ej[0]} [{ej[1]}]", fg_color="#B22222", hover_color="#8B1A1A", width=280)
            btn.configure(command=lambda e=ej, b=btn: seleccionar(e, b))
            btn.pack(pady=5)
        
        #elegir semana 
        ctk.CTkLabel(scroll_ed, text="Semana:").pack(pady=5)
        selector_semana = ctk.CTkOptionMenu(scroll_ed, values=[str(s) for s in semanas], fg_color="#B22222", button_color="#8B1A1A", button_hover_color="#8B1A1A")
        selector_semana.pack(pady=5)
        
        #edicion
        frame_campos = ctk.CTkFrame(scroll_ed, fg_color="transparent")
        
        entries = {}
        campos = ["nombre", "series", "repeticiones", "peso", "rpe", "rir"]
        
        label_error = ctk.CTkLabel(scroll_ed, text="", text_color="red", font=("Arial", 14, "bold"))
        
        def cargar_campos():
            if ejercicio_seleccionado["nombre"] is None:
                label_error.configure(text="Seleccioná un ejercicio.")
                return
            
            label_error.configure(text="")
            
            #Limpiar campos anteriores
            for widget in frame_campos.winfo_children():
                widget.destroy()
            
            numero_semana = int(selector_semana.get())
            datos = obtener_ejercicio_semana_ui(id_rutina, numero_sesion, numero_semana, ejercicio_seleccionado["nombre"])
            
            #Puede tener top set y back off, mostramos cada fila
            for fila in datos:
                ctk.CTkLabel(frame_campos, text=f"─ {fila[6]} ─", font=("Arial", 13, "bold")).pack(pady=5)
                for i, campo in enumerate(campos):
                    ctk.CTkLabel(frame_campos, text=f"{campo.capitalize()}:").pack()
                    entry = ctk.CTkEntry(frame_campos, width=200, placeholder_text=str(fila[i]))
                    entry.pack(pady=3)
                    entries[f"{fila[6]}_{campo}"] = (entry, fila[i], fila[6])
            
            frame_campos.pack(pady=5)
            label_error.pack()
            btn_guardar.pack(pady=10)
            btn_cancelar.pack(pady=5)
        
        ctk.CTkButton(scroll_ed, text="Cargar campos", fg_color="#B22222", hover_color="#8B1A1A", command=cargar_campos).pack(pady=5)
        
        frame_campos.pack_forget()
        
        def guardar():
            numero_semana = int(selector_semana.get())
            
            for key, (entry, valor_original, tipo) in entries.items():
                campo = key.split("_", 1)[1]  #saca el tipo del prefijo
                valor = entry.get()
                if valor == "":
                    valor = str(valor_original)  #mantiene el valor si no escribió nada
                
                # Validaciones
                if campo == "series" and not es_valido_rango(valor):
                    label_error.configure(text=f"Series inválidas ({tipo}).")
                    return
                if campo == "repeticiones" and not es_valido_rango(valor):
                    label_error.configure(text=f"Reps inválidas ({tipo}).")
                    return
                if campo == "peso" and not es_valido_peso(valor):
                    label_error.configure(text=f"Peso inválido ({tipo}).")
                    return
                if campo == "rpe" and not es_valido_rpe(valor):
                    label_error.configure(text=f"RPE inválido ({tipo}).")
                    return
                if campo == "rir" and not es_valido_rir(valor):
                    label_error.configure(text=f"RIR inválido ({tipo}).")
                    return
            
            #Agrupar por tipo y llamar editar_ejercicio_ui
            tipos_procesados = set()
            for key, (entry, valor_original, tipo) in entries.items():
                if tipo in tipos_procesados:
                    continue
                tipos_procesados.add(tipo)
                
                def get_val(t, c):
                    e, vo, _ = entries[f"{t}_{c}"]
                    v = e.get()
                    return v if v != "" else str(vo)
                
                editar_ejercicio_ui(
                    id_rutina, numero_sesion, numero_semana,
                    ejercicio_seleccionado["nombre"], tipo,
                    get_val(tipo, "nombre"),
                    get_val(tipo, "series"),
                    get_val(tipo, "repeticiones"),
                    get_val(tipo, "peso"),
                    get_val(tipo, "rpe"),
                    get_val(tipo, "rir")
                )
            
            ventana_ed.destroy()
        
        btn_guardar = ctk.CTkButton(scroll_ed, text="Guardar", fg_color="#B22222", hover_color="#8B1A1A", command=guardar)
        btn_cancelar = ctk.CTkButton(scroll_ed, text="Cancelar", fg_color="#B22222", hover_color="#8B1A1A", command=ventana_ed.destroy)
        
        label_error.pack()
    
    
    def elegir_ejercicio_grafica(registros, nombres_unicos):
        ventana_sel = ctk.CTkToplevel(app)
        ventana_sel.transient(app)
        aplicar_icono(ventana_sel)
        ventana_sel.title("Elegir ejercicio")
        ventana_sel.geometry("300x300")
        
        ctk.CTkLabel(ventana_sel, text="¿Qué ejercicio graficar?", font=("Arial", 14, "bold")).pack(pady=10)
        
        hay_opciones = False
        for nombre in nombres_unicos:
            regs_filtrados = [r for r in registros if r[1] == nombre]
            if len(regs_filtrados) >= 2:
                hay_opciones = True
                ctk.CTkButton(ventana_sel, text=f"{nombre} ({len(regs_filtrados)} registros)", fg_color="#B22222", hover_color="#8B1A1A", width=250,
                            command=lambda n=nombre, r=regs_filtrados: [abrir_grafica(r, n), ventana_sel.destroy()]).pack(pady=5)
        
        if not hay_opciones:
            ctk.CTkLabel(ventana_sel, text="Ningún ejercicio tiene\n2+ registros para graficar.", text_color="gray").pack(pady=20)         
  
    def abrir_grafica(registros, nombre_ejercicio):
        ventana_graf = ctk.CTkToplevel(app)
        ventana_graf.transient(app)
        aplicar_icono(ventana_graf)
        ventana_graf.title(f"Progreso: {nombre_ejercicio}")
        ventana_graf.geometry("650x650")
        
        # Ordenamos los registros por fecha
        registros_ordenados = sorted(registros, key=lambda r: datetime.strptime(r[7], "%d/%m/%Y"))
        
        fechas = [datetime.strptime(r[7], "%d/%m/%Y") for r in registros_ordenados]
        pesos = [float(r[2]) for r in registros_ordenados]
        rms = [float(r[4]) for r in registros_ordenados]
        
        ctk.CTkLabel(ventana_graf, text=f"Evolución - {nombre_ejercicio}", font=("Arial", 16, "bold")).pack(pady=10)
        
        selector_metrica = ctk.CTkOptionMenu(ventana_graf, values=["Peso", "1RM"], fg_color="#B22222", button_color="#8B1A1A", button_hover_color="#8B1A1A")
        selector_metrica.pack(pady=5)
        
        frame_grafico = ctk.CTkFrame(ventana_graf, fg_color="transparent")
        frame_grafico.pack(fill="both", expand=True, pady=10)
        
        canvas_actual = {"canvas": None}
        
        def dibujar():
            if canvas_actual["canvas"] is not None:
                canvas_actual["canvas"].get_tk_widget().destroy()
            
            metrica = selector_metrica.get()
            valores = pesos if metrica == "Peso" else rms
            etiqueta_y = "Peso (kg)" if metrica == "Peso" else "1RM (kg)"
            
            fig = Figure(figsize=(5, 4), dpi=100)
            ax = fig.add_subplot(111)
            ax.plot(fechas, valores, marker="o", color="#1F6AA5")
            ax.set_xlabel("Fecha")
            ax.set_ylabel(etiqueta_y)
            ax.set_title(f"{metrica} en el tiempo")
            fig.autofmt_xdate()  #rota las fechas para que no se solapen (Ayuda de IA)
            
            canvas = FigureCanvasTkAgg(fig, master=frame_grafico)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            canvas_actual["canvas"] = canvas
        
        selector_metrica.configure(command=lambda _: dibujar())
        dibujar()
        
        ctk.CTkButton(ventana_graf, text="Cerrar", fg_color="#B22222", hover_color="#8B1A1A", command=ventana_graf.destroy).pack(pady=10)
        
    def abrir_rutina(id_rutina, nombre_rutina, nombre_atleta):
        ventana = ctk.CTkToplevel(app)
        ventana.transient(app)
        aplicar_icono(ventana)
        ventana.title(f"{nombre_atleta} - {nombre_rutina}")
        ventana.geometry("800x760")
        
        modo_edicion = ctk.BooleanVar(value=False)

        def toggle_edicion():
            if modo_edicion.get():
                frame_edicion.pack(pady=5)
            else:
                frame_edicion.pack_forget()

        switch_edicion = ctk.CTkSwitch(ventana, text="Modo edición", font=("Arial", 20, "bold"), text_color="red", variable=modo_edicion, command=toggle_edicion)
        switch_edicion.pack(pady=5)

        frame_edicion = ctk.CTkFrame(ventana, fg_color="transparent")
        
        sesiones_disponibles = obtener_sesiones_rutina(id_rutina)

        ctk.CTkLabel(frame_edicion, text="Sesión:", font=("Arial", 18, "bold")).grid(row=0, column=0, padx=5)
        selector_sesion = ctk.CTkOptionMenu(frame_edicion, values=sesiones_disponibles,
                                     fg_color="#B22222", button_color="#B22222",
                                     button_hover_color="#8B1A1A")
        selector_sesion.grid(row=0, column=1, padx=5)

        ctk.CTkButton(frame_edicion, text="Agregar", fg_color="#B22222", hover_color="#8B1A1A", width=80,
            command=lambda: abrir_formulario_agregar(id_rutina, selector_sesion.get())).grid(row=0, column=2, padx=5)
        ctk.CTkButton(frame_edicion, text="Editar", fg_color="#B22222", hover_color="#8B1A1A", width=80,
            command=lambda: abrir_formulario_editar(id_rutina, selector_sesion.get())).grid(row=0, column=3, padx=5)
        ctk.CTkButton(frame_edicion, text="Eliminar", fg_color="#B22222", hover_color="#8B1A1A", width=80,
            command=lambda: abrir_formulario_eliminar(id_rutina, selector_sesion.get())).grid(row=0, column=4, padx=5)

        ctk.CTkLabel(ventana, text=f"{nombre_atleta} - {nombre_rutina}", 
                    font=("Arial", 26, "bold")).pack(pady=10)
        
        scroll = ctk.CTkScrollableFrame(ventana, width=750, height=500)
        scroll.pack(pady=10)
        
        def cargar_contenido_rutina():
            for widget in scroll.winfo_children():
                widget.destroy()
            
            datos = obtener_rutina_completa(id_rutina)
            
            for semana_data in datos["semanas"]:
                semana = semana_data["semana"]
                ctk.CTkLabel(scroll, text=f"Semana {semana[1]}:", 
                            font=("Arial", 24, "bold",), text_color="orange").pack(pady=5)
                
                for sesion_data in semana_data["sesiones"]:
                    sesion = sesion_data["sesion"]
                    ejercicios = sesion_data["ejercicios"]
                    
                    if not ejercicios:
                        continue
                    
                    ctk.CTkLabel(scroll, text=f"  Sesión {sesion[1]}", 
                                font=("Arial", 18, "bold"), text_color="yellow").pack(pady=3)
                    
                    for ejercicio in ejercicios:
                        ctk.CTkLabel(scroll, 
                            text=f"    [{ejercicio[6]}] {ejercicio[0]} | Series: {ejercicio[1]} | Reps: {ejercicio[2]} | Peso (kg): {ejercicio[3]} | RPE: {ejercicio[4]} | RIR: {ejercicio[5]}", font=("Arial", 16, "italic")).pack()
        
        cargar_contenido_rutina()
        
        ctk.CTkButton(ventana, text="Actualizar", fg_color="#B22222", hover_color="#8B1A1A",
                    command=cargar_contenido_rutina).pack(pady=5)
        ctk.CTkButton(ventana, text="Cerrar", fg_color="#B22222", hover_color="#8B1A1A", command=ventana.destroy).pack(pady=10)
        
    def cargar_rutinas_ver():
        for widget in lista_ver_rutinas.winfo_children():
            widget.destroy()
        rutinas = obtener_rutinas()
        if not rutinas:
            ctk.CTkLabel(lista_ver_rutinas, text="No hay rutinas registradas.").pack(pady=5)
        else:
            for rutina in rutinas:
                ctk.CTkButton(lista_ver_rutinas,
                            text=f"{rutina[1]} → {rutina[2]}",fg_color="#B22222", hover_color="#8B1A1A",
                            width=280,
                            command=lambda r=rutina: abrir_rutina(r[0], r[2], r[1])).pack(pady=5)
                
    
    btn_ver = ctk.CTkButton(frame_main, text="Ver mis rutinas", width=250, height=35,font=("Arial", 16, "bold"), fg_color="#B22222", hover_color="#8B1A1A",
                            command=lambda: [mostrar_frame(frame_verrutinas), cargar_rutinas_ver()])
    btn_ver.pack(pady=10)
            
    def mostrar_info():
        ventana_info = ctk.CTkToplevel(app)
        ventana_info.transient(app)
        aplicar_icono(ventana_info)
        ventana_info.title("Acerca de")
        ventana_info.geometry("400x400")
        
        ctk.CTkLabel(ventana_info, text="Gestor de Entrenamientos", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkLabel(ventana_info, text="Desarrollado por Augusto Agesta.\n Estudiante de Licenciatura en informatica.\n Este proyecto fue hecho con la \n idea de aprender conceptos nuevos,\n a la vez que aplico mis conocimientos.\n\n Mi idea es ampliarlo en un futuro, tal vez \n(Servidor, roles, permisos, etc),\n o implementar mas funciones a la vez\n que me dedico a terminar mi carrera\n y desarrollo nuevos proyectos para\n pulir mi experiencia.", font=("Arial", 18)).pack(pady=5)
        ctk.CTkLabel(ventana_info, text="2026 | version 1.0", font=("Arial", 20, "bold"), text_color="red").pack(pady=5)
        ctk.CTkButton(ventana_info, text="Cerrar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana_info.destroy).pack(pady=10)
    
    btn_info = ctk.CTkButton(frame_main, text="i", font=("Georgia", 24, "bold", "italic"), fg_color="#B22222", hover_color="#8B1A1A", width=30, height=30, command=mostrar_info)
    btn_info.place(relx=0, rely=1.0, x=10, y=-40, anchor="sw")


    #Frame gestionar rutinas
    frame_rutinas = ctk.CTkFrame(app)
    frame_rutinas.place(relwidth=1, relheight=1)
    ctk.CTkLabel(frame_rutinas, text="Atletas registrados", font=("Arial", 18, "bold")).pack(pady=5)

    #Lista scrolleable de atletas
    lista_atletas = ctk.CTkScrollableFrame(frame_rutinas, width=300, height=100)
    lista_atletas.pack(pady=5)

    #Frame para agregar atleta
    frame_nuevo_atleta = ctk.CTkFrame(frame_rutinas, fg_color="transparent")
    frame_nuevo_atleta.pack(pady=5)

    entry_atleta = ctk.CTkEntry(frame_nuevo_atleta, width=200, placeholder_text="Nombre del atleta")
    entry_atleta.grid(row=0, column=0, padx=5)

    atleta_seleccionado = {"id": None, "nombre": None}
    boton_atleta_seleccionado = {"btn": None}

    def cargar_atletas():
        boton_atleta_seleccionado["btn"] = None  
        atleta_seleccionado["id"] = None
        atleta_seleccionado["nombre"] = None
        for widget in lista_atletas.winfo_children():
            widget.destroy()
        atletas = obtener_atletas()
        if not atletas:
            ctk.CTkLabel(lista_atletas, text="No hay atletas.").pack(pady=5)
        else:
            for atleta in atletas:
                btn = ctk.CTkButton(lista_atletas, text=atleta[1],fg_color="#B22222", hover_color="#8B1A1A", width=280)
                btn.configure(command=lambda a=atleta, b=btn: seleccionar_atleta_ui(a, b))
                btn.pack(pady=5)

    def seleccionar_atleta_ui(atleta, btn):
        if boton_atleta_seleccionado["btn"] is not None:
            boton_atleta_seleccionado["btn"].configure(fg_color=("#B22222", "#8B1A1A"))
        atleta_seleccionado["id"] = atleta[0]
        atleta_seleccionado["nombre"] = atleta[1]
        btn.configure(fg_color="#889cac")
        boton_atleta_seleccionado["btn"] = btn
        
    def agregar_atleta():
        nombre = entry_atleta.get()
        if nombre == "":
            return
        crear_atleta_ui(nombre)
        entry_atleta.delete(0, "end")
        cargar_atletas()

    def eliminar_atleta():
        if atleta_seleccionado["id"] is None:
            return
        eliminar_atleta_ui(atleta_seleccionado["id"])
        atleta_seleccionado["id"] = None
        atleta_seleccionado["nombre"] = None
        boton_atleta_seleccionado["btn"] = None  
        cargar_atletas()
        cargar_rutinas() 
        
    ctk.CTkButton(frame_nuevo_atleta, text="Agregar",fg_color="#B22222", hover_color="#8B1A1A", width=80, command=agregar_atleta).grid(row=0, column=1, padx=5)
    ctk.CTkButton(frame_nuevo_atleta, text="Eliminar",fg_color="#B22222", hover_color="#8B1A1A", width=80, command=eliminar_atleta).grid(row=0, column=2, padx=5)
            
    ctk.CTkLabel(frame_rutinas, text="Rutinas disponibles", 
                font=("Arial", 20, "bold")).pack(pady=20, padx=60)

    # Lista scrolleable
    lista_rutinas = ctk.CTkScrollableFrame(frame_rutinas, width=300, height=200)
    lista_rutinas.pack(pady=10)

    rutina_seleccionada = {"id": None, "nombre": None}
    
    boton_seleccionado = {"btn": None}
    
    def seleccionar_rutina(rutina, btn):
        if boton_seleccionado["btn"] is not None:
            boton_seleccionado["btn"].configure(fg_color=("#B22222", "#8B1A1A")) 
        
        rutina_seleccionada["id"] = rutina[0]
        rutina_seleccionada["nombre"] = rutina[2]
        btn.configure(fg_color="#889cac") 
        boton_seleccionado["btn"] = btn
    

    def cargar_rutinas():
        boton_seleccionado["btn"] = None
        rutina_seleccionada["id"] = None
        rutina_seleccionada["nombre"] = None
        for widget in lista_rutinas.winfo_children():
            widget.destroy()
        rutinas = obtener_rutinas()
        if not rutinas:
            ctk.CTkLabel(lista_rutinas, text="No hay rutinas registradas.").pack(pady=5)
        else:
            for rutina in rutinas:
                btn = ctk.CTkButton(lista_rutinas, 
                                text=f"{rutina[1]} → {rutina[2]}", fg_color="#B22222", hover_color="#8B1A1A",
                                width=280,
                                command=lambda r=rutina, b=None: seleccionar_rutina(r, b))
                btn.configure(command=lambda r=rutina, b=btn: seleccionar_rutina(r, b))
                btn.pack(pady=5)


    frame_botones = ctk.CTkFrame(frame_rutinas, fg_color="transparent")
    frame_botones.pack(pady=10)

    def abrir_agregar_rutina():
        ventana = ctk.CTkToplevel(app)
        ventana.transient(app)
        aplicar_icono(ventana)
        ventana.title("Agregar Rutina")
        ventana.geometry("350x600")
        
        ctk.CTkLabel(ventana, text="Nueva Rutina", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Selector de atleta
        atletas = obtener_atletas()
        nombres_atletas = [a[1] for a in atletas]
        
        ctk.CTkLabel(ventana, text="Atleta:").pack()
        selector_atleta = ctk.CTkOptionMenu(ventana, values=nombres_atletas,  fg_color="#B22222", button_color="#8B1A1A", button_hover_color="#8B1A1A")
        selector_atleta.pack(pady=5)
        
        # Nombre rutina
        ctk.CTkLabel(ventana, text="Nombre del protocolo:").pack()
        entry_nombre = ctk.CTkEntry(ventana, width=200)
        entry_nombre.pack(pady=5)
        
        # Semanas
        ctk.CTkLabel(ventana, text="Cantidad de semanas:").pack()
        entry_semanas = ctk.CTkEntry(ventana, width=200)
        entry_semanas.pack(pady=5)
        
        # Sesiones
        ctk.CTkLabel(ventana, text="Sesiones por semana:").pack()
        entry_sesiones = ctk.CTkEntry(ventana, width=200)
        entry_sesiones.pack(pady=5)
        
        # REST DAY
        ctk.CTkLabel(ventana, text="¿Tiene REST DAY?").pack()
        def toggle_rest():
            if switch_rest.get():
                entry_rest.configure(state="normal")
            else:
                entry_rest.configure(state="normal")
                entry_rest.delete(0, "end")
                entry_rest.configure(state="disabled")

        switch_rest = ctk.CTkSwitch(ventana, text="", command=toggle_rest)
        switch_rest.pack(pady=5)

        ctk.CTkLabel(ventana, text="Después de qué sesión:").pack()
        entry_rest = ctk.CTkEntry(ventana, width=200, placeholder_text="Ej: 2", state="disabled")
        entry_rest.pack(pady=5)
        
        label_error = ctk.CTkLabel(
            ventana,
            text="",
            font=("Arial", 16, "bold"),
            text_color="red"
        )
        label_error.pack()
        
        def guardar():
            nombre = entry_nombre.get()
            semanas = entry_semanas.get()
            sesiones = entry_sesiones.get()

            if not nombre or not semanas.isdigit() or not sesiones.isdigit():
                label_error.configure(text="Datos inválidos.")
                return

            label_error.configure(text="") 

            id_atleta = [a[0] for a in atletas if a[1] == selector_atleta.get()][0]
            tiene_rest = switch_rest.get()
            donde = int(entry_rest.get()) if tiene_rest else 0

            crear_rutina_ui(id_atleta, nombre, int(semanas), int(sesiones), tiene_rest, donde)
            cargar_rutinas()
            ventana.destroy()
            
        ctk.CTkButton(ventana, text="Guardar",fg_color="#B22222", hover_color="#8B1A1A", command=guardar).pack(pady=10)
        ctk.CTkButton(ventana, text="Cancelar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana.destroy).pack(pady=5)
    
    ctk.CTkButton(frame_botones, text="Agregar",fg_color="#B22222", hover_color="#8B1A1A", width=100, command=abrir_agregar_rutina).grid(row=0, column=0, padx=5)
    
    def abrir_editar_rutina():
        if rutina_seleccionada["id"] is None:
            return
        
        from models.rutina import obtener_rutina_por_id, editar_rutina_ui
        rutina = obtener_rutina_por_id(rutina_seleccionada["id"])
        
        ventana = ctk.CTkToplevel(app)
        ventana.transient(app)
        aplicar_icono(ventana)
        ventana.title("Editar Rutina")
        ventana.geometry("350x300")
        
        ctk.CTkLabel(ventana, text="Editar Rutina", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Nombre actual
        ctk.CTkLabel(ventana, text="Nombre del protocolo:").pack()
        entry_nombre = ctk.CTkEntry(ventana, width=200, placeholder_text=rutina[1])
        entry_nombre.pack(pady=5)
        
        def guardar():
            nuevo_nombre = entry_nombre.get()
            if nuevo_nombre == "":
                nuevo_nombre = rutina[1]
            editar_rutina_ui(rutina_seleccionada["id"], nuevo_nombre)
            cargar_rutinas()
            ventana.destroy()
        
        ctk.CTkButton(ventana, text="Guardar",fg_color="#B22222", hover_color="#8B1A1A", command=guardar).pack(pady=10)
        ctk.CTkButton(ventana, text="Cancelar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana.destroy).pack(pady=5)
    
    
    ctk.CTkButton(frame_botones, text="Editar",fg_color="#B22222", hover_color="#8B1A1A", width=100, command=abrir_editar_rutina).grid(row=0, column=1, padx=5)
    
    
    def eliminar_rutina_ui():
        if rutina_seleccionada["id"] is None:
            print("No hay rutina seleccionada.")
            return
        
        ventana = ctk.CTkToplevel(app)
        ventana.transient(app)
        aplicar_icono(ventana)
        ventana.title("Eliminar Rutina")
        ventana.geometry("300x150")
        
        ctk.CTkLabel(ventana, text=f"¿Eliminar '{rutina_seleccionada['nombre']}'?", 
                    font=("Arial", 14)).pack(pady=20)
        
        def confirmar():
            eliminar_rutina_por_id(rutina_seleccionada["id"])
            rutina_seleccionada["id"] = None
            rutina_seleccionada["nombre"] = None
            cargar_rutinas()
            ventana.destroy()
        
        ctk.CTkButton(ventana, text="Confirmar",fg_color="#B22222", hover_color="#8B1A1A", command=confirmar).pack(side="left", padx=20, pady=10)
        ctk.CTkButton(ventana, text="Cancelar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana.destroy).pack(side="right", padx=20, pady=10)
    
    
    ctk.CTkButton(frame_botones, text="Eliminar",fg_color="#B22222", hover_color="#8B1A1A", width=100, command=eliminar_rutina_ui).grid(row=0, column=2, padx=5)

    btn_volver = ctk.CTkButton(frame_rutinas, text="←", fg_color="#B22222", hover_color="#8B1A1A" , width=40, height=30,
                            command=lambda: mostrar_frame(frame_main))
    btn_volver.place(x=10, y=10)
        
    # Frame ver rutinas
    frame_verrutinas = ctk.CTkFrame(app)
    frame_verrutinas.place(relwidth=1, relheight=1)
    
    
    ctk.CTkLabel(frame_verrutinas, text="Rutinas disponibles", 
             font=("Arial", 20, "bold")).pack(pady=20)

    lista_ver_rutinas = ctk.CTkScrollableFrame(frame_verrutinas, width=300, height=300)
    lista_ver_rutinas.pack(pady=10)

    btn_volver_ver = ctk.CTkButton(frame_verrutinas, text="←", fg_color="#B22222", hover_color="#8B1A1A", width=40, height=30,
                                command=lambda: mostrar_frame(frame_main))
    btn_volver_ver.place(x=10, y=10)
    
   # Frame mi progreso
    frame_miprogreso = ctk.CTkFrame(app)
    frame_miprogreso.place(relwidth=1, relheight=1)
    
    btn_progreso = ctk.CTkButton(frame_main, text="Mi progreso", fg_color="#B22222", hover_color="#8B1A1A" , width=250, height=35,font=("Arial", 16, "bold"),
                            command=lambda: [mostrar_frame(frame_miprogreso), cargar_atletas_progreso()])
    btn_progreso.pack(pady=10)

    btn_volver_progreso = ctk.CTkButton(frame_miprogreso, text="←", fg_color="#B22222", hover_color="#8B1A1A", width=40, height=30,
                                   command=lambda: mostrar_frame(frame_main))
    btn_volver_progreso.place(x=10, y=10)
    
    def abrir_formulario_agregar_progreso():
        if atleta_progreso_seleccionado["id"] is None:
            return
        
        ventana_prog = ctk.CTkToplevel(app)
        ventana_prog.transient(app)
        aplicar_icono(ventana_prog)
        ventana_prog.title("Agregar Registro")
        ventana_prog.geometry("350x650")
        
        scroll_prog = ctk.CTkScrollableFrame(ventana_prog, width=340, height=600)
        scroll_prog.pack(fill="both", expand=True)
        
        ctk.CTkLabel(scroll_prog, text="Nuevo Registro", font=("Arial", 16, "bold")).pack(pady=10)
        
        ctk.CTkLabel(scroll_prog, text="Ejercicio:").pack()
        entry_ejercicio = ctk.CTkEntry(scroll_prog, width=200)
        entry_ejercicio.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="Peso (kg):").pack()
        entry_peso = ctk.CTkEntry(scroll_prog, width=200)
        entry_peso.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="PR (ej: 3-3):").pack()
        entry_pr = ctk.CTkEntry(scroll_prog, width=200)
        entry_pr.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="1RM (kg):").pack()
        entry_rm = ctk.CTkEntry(scroll_prog, width=200)
        entry_rm.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="RPE:").pack()
        entry_rpe = ctk.CTkEntry(scroll_prog, width=200)
        entry_rpe.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="RIR:").pack()
        entry_rir = ctk.CTkEntry(scroll_prog, width=200)
        entry_rir.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="Fecha (DD/MM/AAAA):").pack()
        entry_fecha = ctk.CTkEntry(scroll_prog, width=200)
        entry_fecha.pack(pady=5)
        
        ctk.CTkLabel(scroll_prog, text="Notas:").pack()
        entry_notas = ctk.CTkEntry(scroll_prog, width=200)
        entry_notas.pack(pady=5)
        
        label_error = ctk.CTkLabel(scroll_prog, text="", text_color="red", font=("Arial", 14, "bold"))
        label_error.pack()
        
        def guardar():
            ejercicio = entry_ejercicio.get()
            peso = entry_peso.get()
            pr = entry_pr.get()
            rm = entry_rm.get()
            rpe = entry_rpe.get()
            rir = entry_rir.get()
            fecha = entry_fecha.get()
            notas = entry_notas.get()
            
            if not ejercicio:
                label_error.configure(text="Ingresá un ejercicio.")
                return
            if not es_valido_peso(peso):
                label_error.configure(text="Peso inválido.")
                return
            if not es_valido_rango(pr):
                label_error.configure(text="PR inválido.")
                return
            if not es_valido_peso(rm):
                label_error.configure(text="1RM inválido.")
                return
            if not es_valido_rpe(rpe):
                label_error.configure(text="RPE inválido.")
                return
            if not es_valido_rir(rir):
                label_error.configure(text="RIR inválido.")
                return
            if len(fecha) != 10 or fecha[2] != '/' or fecha[5] != '/':
                label_error.configure(text="Fecha inválida. Usá DD/MM/AAAA.")
                return
            if not notas:
                notas = "-"
            
            registrar_progreso_ui(atleta_progreso_seleccionado["id"], ejercicio, peso, pr, rm, rpe, rir, fecha, notas)
            cargar_historial()
            ventana_prog.destroy()
        
        ctk.CTkButton(scroll_prog, text="Guardar",fg_color="#B22222", hover_color="#8B1A1A", command=guardar).pack(pady=10)
        ctk.CTkButton(scroll_prog, text="Cancelar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana_prog.destroy).pack(pady=5)
    
    ctk.CTkLabel(frame_miprogreso, text="Mi Progreso", font=("Arial", 20, "bold")).pack(pady=20)

    # Lista de atletas
    ctk.CTkLabel(frame_miprogreso, text="Atletas", font=("Arial", 14, "bold")).pack(pady=5)
    lista_atletas_progreso = ctk.CTkScrollableFrame(frame_miprogreso, width=300, height=100)
    lista_atletas_progreso.pack(pady=5)

    ctk.CTkLabel(frame_miprogreso, text="Buscar por ejercicio:", font=("Arial", 16, "italic")).pack()
    entry_busqueda = ctk.CTkEntry(frame_miprogreso, width=300)
    entry_busqueda.pack(pady=5)
    entry_busqueda.bind("<KeyRelease>", lambda e: cargar_historial())
    
    # Lista de registros
    ctk.CTkLabel(frame_miprogreso, text="Historial de progreso", font=("Arial", 20, "bold")).pack(pady=5)
    lista_historial = ctk.CTkScrollableFrame(frame_miprogreso, width=450, height=250)
    lista_historial.pack(pady=5)
    btn_ver_grafica = ctk.CTkButton(frame_miprogreso, text="Ver gráfica", width=200, fg_color="green")
     
    ctk.CTkButton(frame_miprogreso, text="Agregar registro",fg_color="#B22222", hover_color="#8B1A1A", width=200,
              command=lambda: abrir_formulario_agregar_progreso()).pack(pady=5)
    
    atleta_progreso_seleccionado = {"id": None}
    boton_atleta_progreso_seleccionado = {"btn": None}

    def cargar_atletas_progreso():
        boton_atleta_progreso_seleccionado["btn"] = None
        atleta_progreso_seleccionado["id"] = None
        for widget in lista_atletas_progreso.winfo_children():
            widget.destroy()
        for widget in lista_historial.winfo_children():
            widget.destroy()
        atletas = obtener_atletas()
        if not atletas:
            ctk.CTkLabel(lista_atletas_progreso, text="No hay atletas.").pack(pady=5)
        else:
            for atleta in atletas:
                btn = ctk.CTkButton(lista_atletas_progreso, text=atleta[1],fg_color="#B22222", hover_color="#8B1A1A", width=280)
                btn.configure(command=lambda a=atleta, b=btn: seleccionar_atleta_progreso(a, b))
                btn.pack(pady=5)

    def seleccionar_atleta_progreso(atleta, btn):
        if boton_atleta_progreso_seleccionado["btn"] is not None:
            boton_atleta_progreso_seleccionado["btn"].configure(fg_color=("#B22222","#8B1A1A"))
        atleta_progreso_seleccionado["id"] = atleta[0]
        btn.configure(fg_color="#889cac")
        boton_atleta_progreso_seleccionado["btn"] = btn
        cargar_historial()

    def cargar_historial():
        for widget in lista_historial.winfo_children():
            widget.destroy()
        registros = ver_progreso_ui(atleta_progreso_seleccionado["id"])
        
        busqueda = entry_busqueda.get().lower().strip()
        if busqueda:
            registros = [r for r in registros if busqueda in r[1].lower()]
        
        if not registros:
            ctk.CTkLabel(lista_historial, text="No hay registros.").pack(pady=5)
        else:
            for reg in registros:
                texto = f"{reg[7]} | {reg[1]} | {reg[2]}kg | PR: {reg[3]} | 1RM: {reg[4]} | RPE: {reg[5]} | RIR: {reg[6]}\nNotas: {reg[8]}"
                ctk.CTkButton(lista_historial, text=texto,fg_color="#B22222", hover_color="#8B1A1A", width=360, anchor="w",
                            command=lambda r=reg: confirmar_eliminar_progreso(r)).pack(pady=3)
        
        # Mostrar/ocultar botón de gráfica
        nombres_unicos = list(set(r[1] for r in registros))
        
        if busqueda and len(registros) >= 2:
            if len(nombres_unicos) == 1:
                btn_ver_grafica.configure(command=lambda: abrir_grafica(registros, nombres_unicos[0]))
            else:
                btn_ver_grafica.configure(command=lambda: elegir_ejercicio_grafica(registros, nombres_unicos))
            btn_ver_grafica.pack(pady=10)
        else:
            btn_ver_grafica.pack_forget()   
            
    def confirmar_eliminar_progreso(registro):
        ventana = ctk.CTkToplevel(app)
        ventana.transient(app)
        aplicar_icono(ventana)
        ventana.title("Eliminar Registro")
        ventana.geometry("350x150")
        
        ctk.CTkLabel(ventana, text=f"¿Eliminar registro de {registro[1]}?", font=("Arial", 14)).pack(pady=20)
        
        def confirmar():
            eliminar_progreso_ui(registro[0])
            cargar_historial()
            ventana.destroy()
        
        ctk.CTkButton(ventana, text="Confirmar",fg_color="#B22222", hover_color="#8B1A1A", command=confirmar).pack(side="left", padx=20, pady=10)
        ctk.CTkButton(ventana, text="Cancelar",fg_color="#B22222", hover_color="#8B1A1A", command=ventana.destroy).pack(side="right", padx=20, pady=10)
    
    btn_salir = ctk.CTkButton(frame_main, text="Salir", fg_color="#330909", hover_color="#8B1A1A", width=250, height=35,font=("Arial", 16, "bold"), command=app.destroy)
    btn_salir.pack(pady=10)
    
    frame_main.after(100, actualizar_fondo)
    mostrar_frame(frame_main)
    app.mainloop()