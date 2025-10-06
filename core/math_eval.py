"""Safe arithmetic expression evaluator for the calculator."""

from __future__ import annotations

import ast
import math
from typing import Callable, Dict, Union

Number = Union[int, float]

_MAX_NODES = 200

_BINARY_OPERATORS: Dict[type, Callable[[float, float], float]] = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
}

_UNARY_OPERATORS: Dict[type, Callable[[float], float]] = {
    ast.UAdd: lambda x: +x,
    ast.USub: lambda x: -x,
}


class _SafeEvaluator(ast.NodeVisitor):
    """AST visitor that evaluates arithmetic expressions securely."""

    def visit(self, node: ast.AST) -> float:  # type: ignore[override]
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        if isinstance(node, ast.BinOp):
            return self._visit_binop(node)
        if isinstance(node, ast.UnaryOp):
            return self._visit_unaryop(node)
        if isinstance(node, ast.Constant):
            return self._visit_constant(node)
        if isinstance(node, ast.Num):  # pragma: no cover - Py<3.8
            return self._visit_num(node)
        raise ValueError("Operaci?n no permitida")

    def _visit_binop(self, node: ast.BinOp) -> float:
        operator_type = type(node.op)
        operation = _BINARY_OPERATORS.get(operator_type)
        if operation is None:
            raise ValueError("Operaci?n no permitida")
        left = self.visit(node.left)
        right = self.visit(node.right)
        return operation(left, right)

    def _visit_unaryop(self, node: ast.UnaryOp) -> float:
        operator_type = type(node.op)
        operation = _UNARY_OPERATORS.get(operator_type)
        if operation is None:
            raise ValueError("Operaci?n no permitida")
        operand = self.visit(node.operand)
        return operation(operand)

    @staticmethod
    def _visit_constant(node: ast.Constant) -> float:
        value = node.value
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Constante no num?rica")
        return float(value)

    @staticmethod
    def _visit_num(node: ast.Num) -> float:
        value = node.n
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Constante no num?rica")
        return float(value)


def safe_eval_expr(expr: str) -> float:
    """Safely evaluate a simple arithmetic expression.

    Supports +, -, *, /, ^ (mapped to exponentiation), unary minus, and parentheses.
    """

    if expr is None:
        raise ValueError("Expresi?n vac?a")

    sanitized = expr.strip()
    if not sanitized:
        raise ValueError("Expresi?n vac?a")

    normalized = sanitized.replace("^", "**")

    try:
        parsed = ast.parse(normalized, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Expresi?n inv?lida") from exc

    nodes = list(ast.walk(parsed))
    if len(nodes) > _MAX_NODES:
        raise ValueError("Expresi?n demasiado compleja")

    evaluator = _SafeEvaluator()
    value = evaluator.visit(parsed)
    return float(value)


def format_number(x: float) -> str:
    """Format a number for display, keeping the output within 12 characters."""

    if math.isnan(x) or math.isinf(x):
        return str(x)

    if float(x).is_integer():
        text = str(int(round(x)))
        if len(text) <= 12:
            return text
        text = f"{x:.6g}"
        return text[:12]

    rounded = round(x, 8)
    text = f"{rounded:.8f}".rstrip("0").rstrip(".")
    if len(text) <= 12:
        return text

    alt = f"{x:.6g}"
    if len(alt) <= 12:
        return alt
    return alt[:12]


__all__ = ["safe_eval_expr", "format_number"]
