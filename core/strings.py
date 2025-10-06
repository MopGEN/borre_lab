"""Localized text resources used across the UI."""

A11Y_TOGGLE_LABELS = {
    "contrast": "Contraste",
    "size": "Tamaño",
    "patterns_optional": "Patrones (opcional)",
}

SELECTION_SORT_COPY = {
    "intro": "Vamos paso a paso: hallamos el menor y lo llevamos adelante.",
    "instruction": "Compara fichas y guarda el índice con el valor más pequeño.",
    "hint": "Busca el menor restante para colocarlo en la posición actual.",
    "feedback_compare": "Comparé las fichas seleccionadas; seguimos buscando el mínimo.",
    "feedback_swap": "Moví la ficha mínima al frente: se llama Selection Sort.",
    "closing": "Selection Sort sirve para ordenar calificaciones, priorizar tareas o limpiar inventarios.",
}

CALCULATOR_COPY = {
    "intro": "Escribe tu operación o usa los botones.",
    "ready": "Listo. ¿Otra cuenta?",
    "error": "Ups… revisa paréntesis u operadores.",
    "eval": "Resultado: {res}",
}

__all__ = [
    "A11Y_TOGGLE_LABELS",
    "SELECTION_SORT_COPY",
    "CALCULATOR_COPY",
]
