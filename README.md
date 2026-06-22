#  Gestor de Entrenamientos

Aplicación de escritorio para gestionar atletas, rutinas de entrenamiento y progreso en powerlifting. Desarrollada en Python con interfaz gráfica usando CustomTkinter.

Este es mi primer proyecto en Python y mi primera pieza de portfolio. Lo desarrollé como estudiante de 3er año de la Licenciatura en Informática (Uruguay), partiendo de una versión en consola hasta llegar a una aplicación de escritorio completa.

>  **Nota de transparencia:** este proyecto lo construí con la ayuda de Claude (Anthropic) como asistente de programación. Usé la IA para resolver dudas de sintaxis, debuggear errores y aprender conceptos nuevos de CustomTkinter, matplotlib y PIL, pero la arquitectura, la lógica de negocio y las decisiones de diseño del sistema son mías. Creo que saber usar estas herramientas de forma efectiva es parte de las habilidades que un desarrollador necesita hoy en día.

##  Funcionalidades

- **Gestión de atletas:** crear, editar y eliminar atletas.
- **Gestión de rutinas:** rutinas organizadas por semanas y sesiones, con soporte para días de descanso (REST DAY).
- **Gestión de ejercicios:** soporte para series normales, top set y back off, con edición independiente por semana.
- **Seguimiento de progreso:** registro histórico de peso, PR, 1RM, RPE y RIR por ejercicio.
- **Búsqueda en tiempo real:** filtrado de registros de progreso por nombre de ejercicio.
- **Gráficas de evolución:** visualización de progreso (peso o 1RM) a lo largo del tiempo con matplotlib.
- **Interfaz personalizada:** fondo dinámico, modo claro/oscuro automático según el sistema, ícono propio.

##  Capturas de pantalla

| Menú principal | Detalle de rutina |
|---|---|
| ![Menú principal](capturas/1.png) | ![Rutina](capturas/2.png) |

| Mi Progreso | Gráfica de evolución |
|---|---|
| ![Progreso](capturas/3.png) | ![Gráfica](capturas/4.png) |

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

Los `models` no conocen nada de la interfaz gráfica, y la UI no ejecuta queries SQL directamente. Las funciones de los modelos usadas por la interfaz tienen el sufijo `_ui` para diferenciarlas de las versiones de consola.

##  Cómo correrlo

1. Cloná el repositorio:
```bash
git clone https://github.com/AugustoAgesta/gym-training-manager.git
cd gym-training-manager
```

2. Instalá las dependencias:
```bash
pip install -r requirements.txt
```

3. Ejecutá la aplicación:
```bash
python main.py
```

La base de datos se crea automáticamente la primera vez que se ejecuta.

##  Autor

**Augusto Agesta**
Estudiante de Licenciatura en Informática — Uruguay
[LinkedIn](www.linkedin.com/in/augusto-agesta-cabrera-86110b311) | [GitHub](https://github.com/AugustoAgesta)