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
