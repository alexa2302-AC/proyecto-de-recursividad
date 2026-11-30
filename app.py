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
