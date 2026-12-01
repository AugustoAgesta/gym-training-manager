# Power Wolf · Gestor de Entrenamientos

Aplicación de escritorio para gestionar atletas, rutinas de entrenamiento y progreso en powerlifting. Desarrollada en Python con interfaz gráfica usando CustomTkinter.

Este es mi primer proyecto en Python y mi primera pieza de portfolio. Lo desarrollé como estudiante de 3er año de la Licenciatura en Informática (Uruguay), partiendo de una versión en consola hasta llegar a una aplicación de escritorio completa.

>  **Nota de transparencia:** este proyecto lo construí con la ayuda de Claude (Anthropic) como asistente de programación. Usé la IA para resolver dudas de sintaxis, debuggear errores y aprender conceptos nuevos de CustomTkinter, matplotlib y PIL, pero la arquitectura, la lógica de negocio y las decisiones de diseño del sistema son mías. Creo que saber usar estas herramientas de forma efectiva es parte de las habilidades que un desarrollador necesita hoy en día.

##  Funcionalidades

- **Inicio.** Consultá las cantidades de atletas, rutinas y registros. Desde la actividad reciente podés abrir un bloque o el historial de su atleta.
- **Atletas.** Buscá por nombre, editá una ficha o abrí sus rutinas y marcas. La eliminación pide confirmación e incluye el historial asociado.
- **Rutinas.** Creá un bloque con semanas, sesiones y descansos. Duplicalo para el mismo atleta u otro y ajustá las cargas de la copia de forma independiente.
- **Ejercicios.** Cargá series normales, top set y back off. Podés agregar variantes juntas, repetir una prescripción en el bloque o modificar una sola semana.
- **Progreso.** Registrá y editá peso, PR, 1RM, RPE, RIR y notas. Filtrá por ejercicio o período y exportá los resultados a CSV. La gráfica de peso o 1RM indica cuántos registros tienen una fecha y una carga puntual utilizables.
- **Datos y respaldos.** Guardá una copia verificada de SQLite. Si una versión anterior dejó registros sin atleta, podés revisarlos y asignarlos de a uno.

##  Capturas de pantalla

Pantallas de la aplicación con datos ficticios.

| Panel de inicio | Detalle de rutina |
|---|---|
| ![Panel de entrenamiento](capturas/panel.png) | ![Semana y sesión de un bloque](capturas/bloque.png) |

| Mi Progreso | Gráfica de evolución |
|---|---|
| ![Historial filtrable](capturas/historial.png) | ![Evolución de sentadilla](capturas/evolucion.png) |

##  Proceso de diseño

Antes de programar la interfaz, hice bocetos a mano (en Paint) para planificar la distribución de pantallas y el flujo de navegación. Podés verlos en la carpeta [`prototipos/`](prototipos/).

##  Tecnologías

- **Python**
- **CustomTkinter** — interfaz gráfica
- **SQLite** — base de datos
- **Matplotlib** — gráficas de progreso
- **Pillow (PIL)** — procesamiento de imágenes

##  Arquitectura

El proyecto sigue una arquitectura en capas:

```
gimnasio-app/
    main.py
    database/       # Conexión y schema de la base de datos
    models/         # Lógica de negocio y acceso a datos
    utils/          # Validaciones compartidas
    ui/             # Interfaz gráfica (CustomTkinter)
```

Los modelos y la capa de datos manejan las consultas y transacciones SQLite. La interfaz arma las pantallas de escritorio y conserva el modo claro u oscuro del sistema.

##  Cómo correrlo

En la versión preparada para Windows, abrí **Power Wolf.exe** con doble clic. El programa lee `gimnasio.db` de la carpeta del ejecutable. Si lo llevás a otro equipo, colocá una copia de tu base en esa carpeta para continuar con el mismo historial.

También podés ejecutar la aplicación desde el código fuente.

1. Cloná el repositorio:
```bash
git clone https://github.com/AugustoAgesta/gym-training-manager.git
cd gym-training-manager
```

2. Instalá las dependencias:
```bash
python -m pip install -r requirements.txt
```

3. Ejecutá la aplicación:
```bash
python main.py
```

En Windows también podés usar `Abrir gestor.cmd` después de instalar las dependencias. Si la carpeta del programa está vacía de datos, Power Wolf crea la base al abrirse.

## Copias de seguridad

Desde **Datos → Guardar una copia** elegí la carpeta de destino. Cada respaldo recibe un nombre con la fecha y la hora. Para recuperar una copia, cerrá el programa, conservá la base actual en otra carpeta y colocá el respaldo junto al ejecutable o a `main.py` con el nombre `gimnasio.db`.

## Pruebas

Las pruebas de regresión usan bases temporales y se ejecutan desde la raíz del proyecto.

```bash
python -m unittest discover -s tests -v
```

##  Autor

**Augusto Agesta**
Estudiante de Licenciatura en Informática — Uruguay
[LinkedIn](www.linkedin.com/in/augusto-agesta-cabrera-86110b311) | [GitHub](https://github.com/AugustoAgesta)
