# Accessibility Decisions

- Mantenemos un modo de alto contraste con fondos neutros y acentos definidos.
- Las senales clave no dependen solo del color; sumamos texto o iconos de apoyo.
- Todo texto en controles interactivos se limita a dos lineas para conservar la legibilidad.
- El BorrePanel aplica la regla de dos lineas y, segun el mood, combina emoji y borde para reforzar el mensaje sin depender solo del color.
- Para la calculadora usamos un evaluador basado en AST (sin eval) con errores cortos y claros.
- El operador ^ en la UI se interpreta como potencia (transformado a ** internamente).
