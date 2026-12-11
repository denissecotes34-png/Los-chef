# Los Chef - Control de Gastos Personales

**Grupo:** Los Chefs

## Cómo ejecutar
Requiere Python 3.8 o superior. No hay que instalar librerías.

    python main.py        (en Mac/Linux: python3 main.py)

## Funciones
- CRUD de categorías y de gastos (identificados con UUID)
- Filtro por categoría y por rango de fechas
- Total mostrado y total general
- Selector de fecha con calendario

## Arquitectura por capas
    main.py -> ui -> service -> repository -> model

- `model/`: entidades Categoria y Gasto
- `repository/`: almacenamiento en memoria (diccionarios)
- `service/`: validaciones y lógica de negocio
- `ui/`: interfaz Tkinter (ventana y calendario)
- `main.py`: crea las dependencias y las inyecta por constructor

Los datos se guardan en memoria: se borran al cerrar la aplicación.
