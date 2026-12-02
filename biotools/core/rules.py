"""Safe expression evaluation and rule-based interpretation."""

from __future__ import annotations

import ast
import operator
from dataclasses import dataclass, field
from typing import Any

from .errors import ValidationError
from .models import RuleSpec, ToolSpec

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Not: operator.not_,
}

_CMP_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
    ast.Is: operator.is_,
    ast.IsNot: operator.is_not,
}

_FUNCTIONS = {
    "abs": abs,
    "min": min,
    "max": max,
    "round": round,
    "len": len,
    "int": int,
    "float": float,
    "str": str,
    "sum": sum,
}

_ALLOWED_NODES = (
    ast.Expression,
    ast.BoolOp,
    ast.BinOp,
    ast.UnaryOp,
    ast.Compare,
    ast.Name,
    ast.Load,
    ast.Constant,
    ast.Call,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.USub,
    ast.UAdd,
    ast.Not,
    ast.And,
    ast.Or,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.In,
    ast.NotIn,
    ast.Is,
    ast.IsNot,
    ast.Tuple,
    ast.List,
)


def safe_eval(expression: str, names: dict[str, Any]) -> Any:
    """Evaluate a small, side-effect free Python expression.

    Only comparisons, boolean logic, arithmetic and a whitelist of builtins are
    allowed.  Attribute access, subscripting, comprehensions and imports are
    rejected.
    """
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValidationError(f"invalid expression {expression!r}: {exc}") from exc
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise ValidationError(
                f"unsupported syntax in expression {expression!r}: "
                f"{type(node).__name__}"
            )
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
                raise ValidationError(
                    f"unsupported function in expression {expression!r}"
                )
        if isinstance(node, ast.Name) and node.id not in names and node.id not in _FUNCTIONS:
            raise ValidationError(
                f"unknown name {node.id!r} in expression {expression!r}"
            )
    code = compile(tree, filename="<rule>", mode="eval")
    env = {"__builtins__": {}, **_FUNCTIONS, **names}
    try:
        return eval(code, env, {})  # noqa: S307 - AST is validated above
    except Exception as exc:
        raise ValidationError(f"failed to evaluate {expression!r}: {exc}") from exc


@dataclass
class TriggeredRule:
    id: str
    level: str
    title: str
    message: str
    suggestion: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "level": self.level,
            "title": self.title,
            "message": self.message,
            "suggestion": self.suggestion,
        }


@dataclass
class RuleOutcome:
    triggered: list[TriggeredRule] = field(default_factory=list)
    grade: str = "pass"
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "grade": self.grade,
            "triggered": [rule.as_dict() for rule in self.triggered],
            "errors": self.errors,
        }


class _SafeFormatDict(dict):
    def __missing__(self, key: str) -> str:  # type: ignore[override]
        return "{" + key + "}"


def _format_message(template: str, metrics: dict[str, Any], displays: dict[str, str]) -> str:
    values: dict[str, Any] = {}
    for key, value in metrics.items():
        values[key] = value if value is not None else "N/A"
    for key, display in displays.items():
        values.setdefault(key, display)
    try:
        return template.format_map(_SafeFormatDict(values))
    except Exception:
        return template


def evaluate_rules(
    spec: ToolSpec,
    metrics: dict[str, Any],
    displays: dict[str, str] | None = None,
) -> RuleOutcome:
    displays = displays or {}
    outcome = RuleOutcome()
    rank = {"good": 0, "info": 1, "warning": 2, "critical": 3}
    max_level = 0
    for rule in spec.interpretation.rules:
        try:
            matched = bool(safe_eval(rule.when, metrics))
        except ValidationError as exc:
            outcome.errors.append(f"{rule.id}: {exc}")
            continue
        if not matched:
            continue
        outcome.triggered.append(
            TriggeredRule(
                id=rule.id,
                level=rule.level,
                title=rule.title,
                message=_format_message(rule.message, metrics, displays),
                suggestion=rule.suggestion,
            )
        )
        max_level = max(max_level, rank.get(rule.level, 0))
    if max_level >= rank["critical"]:
        outcome.grade = "fail"
    elif max_level >= rank["warning"]:
        outcome.grade = "warn"
    else:
        outcome.grade = "pass"
    outcome.triggered.sort(key=lambda r: rank.get(r.level, 0), reverse=True)
    return outcome


def validate_rules(spec: ToolSpec) -> list[str]:
    """Check rule expressions reference known metrics."""
    issues: list[str] = []
    metric_ids = {metric.id for metric in spec.metrics}
    # Probe every identifier in each rule expression.
    for rule in spec.interpretation.rules:
        try:
            tree = ast.parse(rule.when, mode="eval")
        except SyntaxError as exc:
            issues.append(f"rule {rule.id}: syntax error: {exc}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                if node.id not in metric_ids and node.id not in _FUNCTIONS:
                    issues.append(
                        f"rule {rule.id}: unknown metric {node.id!r}"
                    )
            elif isinstance(node, ast.Call):
                if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
                    issues.append(f"rule {rule.id}: unsupported function call")
            elif not isinstance(node, _ALLOWED_NODES):
                issues.append(
                    f"rule {rule.id}: unsupported syntax {type(node).__name__}"
                )
    return issues
