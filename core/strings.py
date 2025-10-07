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

DIALOGS = {
    "bubble": {
        "intro": "Tenemos una fila de n\u00fameros como si fueran globos 🎈. Comparamos vecinos: si el de la izquierda es m\u00e1s grande, \u00a1cambian de lugar!",
        "compare_keep": "Revis\u00e9 dos globos vecinos. Est\u00e1n en buen orden, seguimos con los siguientes.",
        "compare_swap": "\u00a1Cambio! El globo de la izquierda era m\u00e1s grande, as\u00ed que lo pas\u00e9 a la derecha.",
        "pass_done": "Termin\u00f3 un recorrido por la fila. El globo m\u00e1s grande se fue al final. \u00a1Vamos de nuevo desde el inicio!",
        "finished_m1": "\u00a1Lo hiciste muy bien! Ordenaste la fila comparando vecinos y cambi\u00e1ndolos cuando hac\u00eda falta. As\u00ed es como ordenan muchos programas simples listas de cosas: puntajes, alturas o hasta calificaciones. Si sigues practicando, podr\u00e1s crear juegos, apps o robots que organicen informaci\u00f3n solitos.",
        "finished_m2": "A este m\u00e9todo le llamamos Burbuja (Bubble Sort). No es el m\u00e1s r\u00e1pido para listas enormes, pero es perfecto para aprender c\u00f3mo funciona el orden paso a paso. \u00a1Gran trabajo! 🥳",
    },
    "select": {
        "intro": "Imagina que tienes tarjetas con n\u00fameros como si fueran fichas de biblioteca 📚. Buscamos el n\u00famero m\u00e1s peque\u00f1o y lo llevamos al frente.",
        "compare_keep": "Estoy buscando el m\u00e1s peque\u00f1o de los que faltan. Este no es m\u00e1s peque\u00f1o, sigo mirando\u2026",
        "compare_take": "\u00a1Encontr\u00e9 uno m\u00e1s peque\u00f1o! Lo marco para llevarlo al frente al terminar la b\u00fasqueda.",
        "place_min": "Listo: coloqu\u00e9 el m\u00e1s peque\u00f1o en la primera posici\u00f3n libre. Ahora repetimos con lo que queda.",
        "finished_m1": "\u00a1Excelente! Fuiste encontrando el m\u00e1s peque\u00f1o y poni\u00e9ndolo al frente. Con esta idea, muchas apps acomodan cosas: del precio m\u00e1s bajo al m\u00e1s alto, o de la fecha m\u00e1s antigua a la m\u00e1s reciente. Practicar estas \u2018recetas\u2019 te acerca a crear tus propios programas.",
        "finished_m2": "A este m\u00e9todo le llamamos Selecci\u00f3n (Selection Sort). Es claro y ordenado: primero el m\u00e1s peque\u00f1o, luego el siguiente\u2026 \u00a1Muy bien hecho! 🌟",
    },
}

__all__ = [
    "A11Y_TOGGLE_LABELS",
    "SELECTION_SORT_COPY",
    "CALCULATOR_COPY",
    "BUBBLE_SORT_COPY",
    "DIALOGS",
    "TOGGLE_CONTRAST",
    "TOGGLE_SIZE",
    "BORRE_STATE_HINT",
]
