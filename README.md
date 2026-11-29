# proyecto-de-recursividad
# Instrucciones del Proyecto: Explorador y Calculador Recursivo de Carpetas (Python + NiceGUI)

## 1. Objetivo General
Desarrollar una aplicación web interactiva en **Python** utilizando **NiceGUI** que ejemplifique un uso real de la **recursividad** mediante el recorrido jerárquico de carpetas y archivos en el sistema de archivos local, calculando tamaños acumulados, conteos y profundidad de anidación de forma clara y didáctica.

## 2. Objetivos Específicos
- Implementar funciones recursivas limpias, legibles y bien documentadas, identificando explícitamente el **caso base** y el **paso recursivo**.
- Manejar de forma segura errores comunes del sistema de archivos (rutas inexistentes, `PermissionError`, `OSError` o enlaces simbólicos problemáticos) sin detener la aplicación.
- Construir una interfaz web en **NiceGUI** que permita ingresar o seleccionar una ruta, visualizar el resultado recursivo y filtrar archivos por extensión.
- Servir como material de aprendizaje progresivo para comprender cómo se comportan las llamadas recursivas en estructuras anidadas.

## 3. Características de la Aplicación (Enfoque de lo Sencillo a lo Más Complejo)

### Nivel 1: Cálculo Recursivo de Tamaño (Básico)
- Función `calcular_tamano_recursivo(ruta: Path) -> int`:
  - **Caso base:** si `ruta` es un archivo, retorna su tamaño en bytes (`ruta.stat().st_size`); si ocurre un error de acceso o la ruta no existe, retorna `0`.
  - **Paso recursivo:** si `ruta` es un directorio, itera sobre sus elementos y suma `calcular_tamano_recursivo(hijo)` para cada uno.

### Nivel 2: Construcción Jerárquica del Árbol (Intermedio)
- Función `analizar_directorio_recursivo(ruta: Path, nivel: int = 0, extension: str | None = None) -> dict`:
  - Genera un diccionario con:
    - `nombre`: nombre del archivo o carpeta.
    - `ruta`: ruta completa como texto.
    - `es_directorio`: booleano (`True` / `False`).
    - `nivel`: profundidad actual dentro de la recursión (`0` para la raíz).
    - `tamano_bytes`: tamaño propio (si es archivo) o suma recursiva de sus hijos (si es carpeta).
    - `cantidad_archivos` y `cantidad_carpetas`: acumulados recursivamente.
    - `profundidad_maxima`: nivel más profundo alcanzado en esa rama.
    - `hijos`: lista de nodos resultantes de llamar recursivamente a `analizar_directorio_recursivo`.

### Nivel 3: Formateo y Filtrado Recursivo (Intermedio - Avanzado)
- Formateo legible de bytes (`B`, `KB`, `MB`, `GB`) para mostrar en la interfaz.
- Filtro opcional por extensión (por ejemplo `.py`, `.md`, `.txt`, `.json`) respetando la estructura de carpetas que contengan coincidencias.

### Nivel 4: Interfaz Web con NiceGUI (Presentación)
- Campo de entrada para escribir o pegar la ruta de una carpeta (con la ruta actual del proyecto cargada por defecto).
- Input opcional para filtrar por extensión de archivo.
- Botón **Analizar** para ejecutar el recorrido recursivo.
- Tarjetas/resumen con:
  - Tamaño total calculado.
  - Total de carpetas y archivos.
  - Profundidad máxima alcanzada.
- Vista jerárquica (usando `ui.tree`) que permita inspeccionar carpetas y subcarpetas.

## 4. Estructura Sugerida del Proyecto
```text
proyecto_recursividad_nicegui/
├── instrucciones.md
├── requirements.txt
├── recursividad_fs.py     # Lógica recursiva pura (fácil de probar y entender)
└── app.py                 # Interfaz web construida con NiceGUI
```

## 5. Código Base Funcional

### `requirements.txt`
```text
nicegui>=2.0.0
```

### `recursividad_fs.py`
```python
from __future__ import annotations

from pathlib import Path
from typing import Any


def formatear_tamano(tamano_bytes: int) -> str:
    """Convierte bytes a una unidad legible (B, KB, MB, GB)."""
    unidades = ["B", "KB", "MB", "GB", "TB"]
    valor = float(max(0, tamano_bytes))
    for unidad in unidades:
        if valor < 1024.0 or unidad == unidades[-1]:
            if unidad == "B":
                return f"{int(valor)} {unidad}"
            return f"{valor:.2f} {unidad}"
        valor /= 1024.0
    return f"{tamano_bytes} B"


def normalizar_extension(extension: str | None) -> str | None:
    """Normaliza una extensión como 'py' o '.py' a '.py' en minúsculas."""
    if not extension:
        return None
    limpia = extension.strip().lower()
    if not limpia:
        return None
    return limpia if limpia.startswith(".") else f".{limpia}"


def calcular_tamano_recursivo(ruta: Path) -> int:
    """
    Calcula de forma recursiva el tamaño total en bytes de un archivo o carpeta.

    - Caso base: si es archivo, devuelve su tamaño; si falla el acceso, devuelve 0.
    - Paso recursivo: si es carpeta, suma el tamaño de cada elemento interno.
    """
    try:
        if not ruta.exists():
            return 0
        if ruta.is_file():
            return ruta.stat().st_size
        if ruta.is_dir():
            total = 0
            for elemento in ruta.iterdir():
                total += calcular_tamano_recursivo(elemento)
            return total
    except (PermissionError, OSError):
        return 0
    return 0


def analizar_directorio_recursivo(
    ruta: Path,
    nivel: int = 0,
    extension: str | None = None,
) -> dict[str, Any] | None:
    """
    Recorre recursivamente una ruta y construye un árbol con tamaños y conteos.
    Si se especifica `extension`, conserva archivos coincidentes y carpetas
    que contengan al menos una coincidencia en su descendencia.
    """
    ext_objetivo = normalizar_extension(extension)

    try:
        if not ruta.exists():
            return None

        # Caso base 1: la ruta actual es un archivo
        if ruta.is_file():
            coincide = True if ext_objetivo is None else ruta.suffix.lower() == ext_objetivo
            if not coincide:
                return None
            tamano = ruta.stat().st_size
            return {
                "id": str(ruta.resolve()),
                "nombre": ruta.name,
                "ruta": str(ruta.resolve()),
                "es_directorio": False,
                "nivel": nivel,
                "tamano_bytes": tamano,
                "tamano_legible": formatear_tamano(tamano),
                "cantidad_archivos": 1,
                "cantidad_carpetas": 0,
                "profundidad_maxima": nivel,
                "hijos": [],
            }

        # Paso recursivo: la ruta actual es un directorio
        if ruta.is_dir():
            hijos: list[dict[str, Any]] = []
            tamano_total = 0
            archivos_total = 0
            carpetas_total = 0
            profundidad_max = nivel

            try:
                elementos = sorted(
                    ruta.iterdir(),
                    key=lambda p: (not p.is_dir(), p.name.lower()),
                )
            except (PermissionError, OSError):
                elementos = []

            for elemento in elementos:
                # Evitar seguir enlaces simbólicos que apunten a directorios para prevenir ciclos
                if elemento.is_symlink() and elemento.is_dir():
                    continue

                nodo_hijo = analizar_directorio_recursivo(
                    elemento,
                    nivel=nivel + 1,
                    extension=ext_objetivo,
                )
                if nodo_hijo is not None:
                    hijos.append(nodo_hijo)
                    tamano_total += nodo_hijo["tamano_bytes"]
                    archivos_total += nodo_hijo["cantidad_archivos"]
                    carpetas_total += nodo_hijo["cantidad_carpetas"] + (
                        1 if nodo_hijo["es_directorio"] else 0
                    )
                    if nodo_hijo["profundidad_maxima"] > profundidad_max:
                        profundidad_max = nodo_hijo["profundidad_maxima"]

            # Si hay filtro de extensión y no es la raíz (nivel > 0) y no tiene hijos válidos, omitir
            if ext_objetivo is not None and nivel > 0 and len(hijos) == 0:
                return None

            nombre_visible = ruta.name if ruta.name else str(ruta)
            return {
                "id": str(ruta.resolve()),
                "nombre": nombre_visible,
                "ruta": str(ruta.resolve()),
                "es_directorio": True,
                "nivel": nivel,
                "tamano_bytes": tamano_total,
                "tamano_legible": formatear_tamano(tamano_total),
                "cantidad_archivos": archivos_total,
                "cantidad_carpetas": carpetas_total,
                "profundidad_maxima": profundidad_max,
                "hijos": hijos,
            }

    except (PermissionError, OSError):
        return None

    return None


def arbol_a_nodos_nicegui(nodo: dict[str, Any]) -> dict[str, Any]:
    """Transforma el árbol recursivo a la estructura esperada por `ui.tree`."""
    icono = "folder" if nodo["es_directorio"] else "description"
    etiqueta = f"{nodo['nombre']}  ({nodo['tamano_legible']})"
    return {
        "id": nodo["id"],
        "label": etiqueta,
        "icon": icono,
        "children": [arbol_a_nodos_nicegui(hijo) for hijo in nodo.get("hijos", [])],
    }
```

### `app.py`
```python
from pathlib import Path
from nicegui import ui

from recursividad_fs import (
    analizar_directorio_recursivo,
    arbol_a_nodos_nicegui,
)


def construir_interfaz() -> None:
    ui.page_title("Recursividad con Python + NiceGUI")

    with ui.column().classes("w-full max-w-5xl mx-auto p-6 gap-4"):
        ui.label("Explorador Recursivo de Carpetas").classes("text-2xl font-bold")
        ui.label(
            "Ejemplo real de recursividad: cálculo acumulado de tamaño y recorrido jerárquico."
        ).classes("text-sm text-gray-600")

        with ui.card().classes("w-full p-4"):
            with ui.row().classes("w-full items-end gap-3 flex-wrap"):
                ruta_input = ui.input(
                    label="Ruta de la carpeta",
                    value=str(Path.cwd()),
                    placeholder="Ej. C:/Users/tu_usuario/Documentos",
                ).classes("flex-1 min-w-[260px]")

                ext_input = ui.input(
                    label="Filtrar extensión (opcional)",
                    placeholder="Ej. .py, .md, .txt",
                ).classes("w-48")

                analizar_btn = ui.button("Analizar", icon="search").props("color=primary")

        # Tarjetas de resumen
        with ui.grid(columns=4).classes("w-full gap-3"):
            with ui.card().classes("p-3"):
                ui.label("Tamaño total").classes("text-xs text-gray-500")
                lbl_tamano = ui.label("0 B").classes("text-lg font-semibold")

            with ui.card().classes("p-3"):
                ui.label("Carpetas").classes("text-xs text-gray-500")
                lbl_carpetas = ui.label("0").classes("text-lg font-semibold")

            with ui.card().classes("p-3"):
                ui.label("Archivos").classes("text-xs text-gray-500")
                lbl_archivos = ui.label("0").classes("text-lg font-semibold")

            with ui.card().classes("p-3"):
                ui.label("Profundidad máx.").classes("text-xs text-gray-500")
                lbl_profundidad = ui.label("0").classes("text-lg font-semibold")

        lbl_estado = ui.label("").classes("text-sm text-amber-700")

        # Contenedor del árbol recursivo
        with ui.card().classes("w-full p-4"):
            ui.label("Estructura recursiva").classes("text-base font-semibold mb-2")
            contenedor_arbol = ui.column().classes("w-full")

        def ejecutar_analisis() -> None:
            contenedor_arbol.clear()
            lbl_estado.text = ""

            ruta_texto = (ruta_input.value or "").strip()
            if not ruta_texto:
                lbl_estado.text = "Por favor ingresa una ruta válida."
                return

            ruta_obj = Path(ruta_texto)
            if not ruta_obj.exists() or not ruta_obj.is_dir():
                lbl_estado.text = "La ruta no existe o no corresponde a una carpeta."
                lbl_tamano.text = "0 B"
                lbl_carpetas.text = "0"
                lbl_archivos.text = "0"
                lbl_profundidad.text = "0"
                return

            resultado = analizar_directorio_recursivo(
                ruta_obj,
                nivel=0,
                extension=ext_input.value,
            )
            if resultado is None:
                lbl_estado.text = "No se encontraron elementos con el filtro indicado."
                lbl_tamano.text = "0 B"
                lbl_carpetas.text = "0"
                lbl_archivos.text = "0"
                lbl_profundidad.text = "0"
                return

            lbl_tamano.text = resultado["tamano_legible"]
            lbl_carpetas.text = str(resultado["cantidad_carpetas"])
            lbl_archivos.text = str(resultado["cantidad_archivos"])
            lbl_profundidad.text = str(resultado["profundidad_maxima"])

            with contenedor_arbol:
                nodo_ui = arbol_a_nodos_nicegui(resultado)
                arbol = ui.tree([nodo_ui], label_key="label", tick_strategy="leaf")
                arbol.expand([nodo_ui["id"]])

        analizar_btn.on_click(ejecutar_analisis)
        ejecutar_analisis()


construir_interfaz()
ui.run(title="Recursividad - NiceGUI", reload=False)
```

## 6. Instrucciones para tu Agente de IA en VS Code
1. Crea los archivos `requirements.txt`, `recursividad_fs.py` y `app.py` en la carpeta del proyecto siguiendo las especificaciones anteriores.
2. Verifica o crea un entorno virtual de Python en el proyecto e instala las dependencias de `requirements.txt`.
3. Ejecuta `python app.py` y confirma que la interfaz en NiceGUI abra sin errores.
4. Si realizas mejoras o pruebas adicionales, mantén separada la lógica recursiva (`recursividad_fs.py`) de la interfaz (`app.py`) y explica brevemente los cambios realizados.
