from database.schema import crear_tablas
from ui.app import iniciar_app


if __name__ == "__main__":
    crear_tablas()
    iniciar_app()
