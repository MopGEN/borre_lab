"""Localized text resources used across the UI."""

TOGGLE_CONTRAST = "Alto contraste"
TOGGLE_SIZE = "Tamaño de texto"
BORRE_STATE_HINT = "¿Te doy una pista?"

A11Y_TOGGLE_LABELS = {
    "contrast": TOGGLE_CONTRAST,
    "size": TOGGLE_SIZE,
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

BUBBLE_SORT_COPY = {
    "intro": "Hacemos burbujas: comparamos parejas y las grandes suben al final.",
    "compare": "Comparando posiciones {left} y {right}.",
    "swap": "Intercambio hecho, la ficha mayor se desplaza a la derecha.",
    "pass_complete": "Terminamos una pasada. Seguimos con la siguiente.",
    "finished": "Lista ordenada. Burbuja lista para usar en inventarios o rankings.",
    "reset": "Nuevo tablero mezclado. Usa Siguiente paso para avanzar.",
    "bubble_intro": "Comparamos vecinos. Si el de la izquierda es más grande, ¡cambian de lugar!",
    "bubble_compare": "¿{a} y {b}? Veamos…",
    "bubble_swap": "¡Cambio! El más pequeño va a la izquierda.",
    "bubble_pass": "Fin de la vuelta {pasada}. Falta menos.",
    "bubble_finish": "¡Orden perfecto! 🫧 Burbuja completa.",
    "bubble_hint": "Si no hay cambios en una vuelta, ¡ya está ordenado!",
}

__all__ = [
    "A11Y_TOGGLE_LABELS",
    "SELECTION_SORT_COPY",
    "CALCULATOR_COPY",
    "BUBBLE_SORT_COPY",
    "TOGGLE_CONTRAST",
    "TOGGLE_SIZE",
    "BORRE_STATE_HINT",
]
