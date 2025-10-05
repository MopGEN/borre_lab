# Borre Lab

## Cómo ejecutar
- Instala dependencias estándar de Python 3 (no se requieren paquetes externos).
- Ejecuta `python app.py` desde la carpeta raíz para lanzar la interfaz Tkinter.

## Objetivo del minijuego
- Aprender Selection Sort identificando el menor restante y llevándolo al frente.
- Alterna entre listas de 6 u 8 fichas; cambia el valor y presiona **Reiniciar** para regenerar.
- Usa **Siguiente paso** para avanzar, **Pista** para recibir ayuda y **Reiniciar** para mezclar.

## Accesibilidad integrada
- La toolbar superior permite alternar contraste normal/alto y tamaño de texto S/M/L.
- Los ajustes se propagan al marco activo e incluyen el panel lateral, botones y canvas.
- El modo de alto contraste remaqueta colores de fondo y fichas para mayor legibilidad.

## Flujo rápido del minijuego
1. Lee la introducción de Borre y pulsa **Siguiente paso** para inicializar.
2. Observa comparaciones sucesivas; el contador muestra Comparaciones, Intercambios y Paso.
3. Cuando se complete la pasada interna, coloca (tap) la ficha mínima en el slot activo o deja que el botón realice el intercambio.
4. Repite hasta que Borre anuncie el cierre, con aplicaciones prácticas del algoritmo.