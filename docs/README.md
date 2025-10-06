# Borre Lab

## Cómo ejecutar
- Instala dependencias estándar de Python 3 (no se requieren paquetes externos).
- Ejecuta `python app.py` desde la carpeta raíz para lanzar la interfaz Tkinter.

## Objetivo del minijuego
- Aprender Selection Sort identificando el menor restante y llevándolo al frente.
- Alterna entre listas de 6 u 8 fichas; cambia el valor y presiona **Reiniciar** para regenerar.
- Usa **Siguiente paso** para avanzar, **Pista** para recibir ayuda y **Reiniciar** para mezclar.

## Borre y la Burbuja
- Objetivo: mostrar cómo Bubble Sort desplaza los valores mayores comparando parejas vecinas.
- Cómo jugar: elige 6 u 8 fichas, pulsa **Reiniciar** para mezclar y luego **Siguiente paso** para seguir el recorrido burbuja a burbuja; las frases de Borre explican cada comparación, intercambio y fin de pasada.
- Qué mide: contadores de comparaciones, intercambios, pasadas completadas y pasos totales (siempre se cumple `Pasos = Comparaciones + Intercambios`).
- Nota pedagógica: cuando una pasada termina sin intercambios, la lista ya está ordenada por completo.

## Accesibilidad integrada
- La toolbar superior permite alternar contraste normal/alto y tamaño de texto S/M/L.
- Los ajustes se propagan al marco activo e incluyen el panel lateral, botones y canvas.
- El modo de alto contraste remaqueta colores de fondo y fichas para mayor legibilidad.

## Flujo rápido del minijuego
1. Lee la introducción de Borre y pulsa **Siguiente paso** para inicializar.
2. Observa comparaciones sucesivas; el contador muestra Comparaciones, Intercambios y Paso.
3. Cuando se complete la pasada interna, coloca (tap) la ficha mínima en el slot activo o deja que el botón realice el intercambio.
4. Repite hasta que Borre anuncie el cierre, con aplicaciones prácticas del algoritmo.

## Calculadora
- Construye la expresión con el teclado o la cuadrícula; los símbolos visibles (`÷`, `×`, `−`) se sincronizan con la expresión segura.
- Borre muestra la introducción, avisa de errores y confirma resultados.
- QA verificado: `2+2=` → `4`, `((3+5)/2)*4=` → `16`, `1..2` bloquea el segundo punto, `5++6` mantiene un único `+`, `((2+3)=` marca la expresión inválida.
- Atajos de teclado: `Enter`/`Intro` (incluye el numpad) ejecuta `=`, `Backspace` borra un símbolo, `Esc` regresa al menú; dígitos, operadores, paréntesis y `.` desde el teclado replican la cuadrícula.
- Ejemplo rápido: `((3+5)/2)*4` seguido de `=` muestra `16` junto al mensaje motivador de Borre.
