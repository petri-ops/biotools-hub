"""Result discovery, metric extraction and table previews."""

from __future__ import annotations

import csv
import glob as globlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from ..core.errors import ValidationError
from ..core.models import MetricSource, MetricSpec, ToolSpec
from ..core.render import RenderContext, render_template
from ..core.rules import safe_eval
from ..core.util import human_size

CUSTOM_PARSERS: dict[str, Callable[[Path, MetricSource], Any]] = {}


def _flatten_numbers(value: Any) -> list[float]:
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, (list, tuple)):
        numbers: list[float] = []
        for item in value:
            numbers.extend(_flatten_numbers(item))
        return numbers
    return []


def _mean_json_list(path: Path, source: MetricSource) -> float:
    data = json.loads(_read_text(path, source.encoding))
    if not source.path:
        raise ValidationError("mean_json_list requires a path")
    values = _flatten_numbers(_json_get(data, source.path))
    if not values:
        raise ValidationError(f"no numeric values at {source.path}")
    return sum(values) / len(values)


CUSTOM_PARSERS["mean_json_list"] = _mean_json_list


@dataclass
class ResultRecord:
    id: str
    path: str | None
    description: str = ""
    format: str = "file"
    exists: bool = False
    size: int | None = None
    matches: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "path": self.path,
            "description": self.description,
            "format": self.format,
            "exists": self.exists,
            "size": self.size,
            "size_human": human_size(self.size),
        }


@dataclass
class MetricResult:
    id: str
    label: str
    value: Any
    display: str
    unit: str = ""
    reference: str | None = None
    error: str | None = None
    required: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "value": self.value,
            "display": self.display,
            "unit": self.unit,
            "reference": self.reference,
            "error": self.error,
            "required": self.required,
        }


def _resolve_file(outdir: Path, pattern: str) -> Path | None:
    path = Path(pattern)
    if not path.is_absolute():
        path = outdir / path
    text = str(path)
    if any(ch in text for ch in "*?["):
        matches = sorted(globlib.glob(text, recursive=True))
        return Path(matches[0]) if matches else None
    return path if path.exists() else None


def collect_results(
    spec: ToolSpec,
    outdir: Path,
    ctx: RenderContext | None = None,
) -> list[ResultRecord]:
    records: list[ResultRecord] = []
    for result in spec.results:
        pattern = (
            render_template(result.path, ctx, mode="path") if ctx is not None else result.path
        )
        matches = sorted(
            str(p)
            for p in globlib.glob(str(outdir / pattern), recursive=True)
            if Path(p).exists()
        )
        primary = matches[0] if matches else None
        size = Path(primary).stat().st_size if primary else None
        records.append(
            ResultRecord(
                id=result.id,
                path=primary,
                description=result.description,
                format=result.format,
                exists=bool(primary),
                size=size,
                matches=matches,
            )
        )
    return records


def _result_map(records: list[ResultRecord]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for record in records:
        if record.path:
            mapping[record.id] = record.path
    return mapping


def _json_get(data: Any, path: str) -> Any:
    current = data
    for part in path.split("."):
        if not part:
            continue
        # Support list indices: key[0] or [0]
        match = re.fullmatch(r"([^\[]*)(?:\[(\d+)\])?", part)
        if not match:
            raise KeyError(path)
        key, index = match.group(1), match.group(2)
        if key:
            if not isinstance(current, dict) or key not in current:
                raise KeyError(path)
            current = current[key]
        if index is not None:
            if not isinstance(current, (list, tuple)):
                raise KeyError(path)
            current = current[int(index)]
    return current


def _read_text(path: Path, encoding: str = "utf-8") -> str:
    try:
        return path.read_text(encoding=encoding, errors="replace")
    except OSError as exc:
        raise ValidationError(f"cannot read {path}: {exc}") from exc


def _read_table(path: Path, delimiter: str = "\t") -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        if delimiter == "\t" and "," in sample and "\t" not in sample:
            delimiter = ","
        reader = csv.DictReader(handle, delimiter=delimiter)
        rows = [dict(row) for row in reader]
        return list(reader.fieldnames or []), rows


def _cast(value: Any, metric: MetricSpec) -> Any:
    if value is None:
        return None
    if metric.type == "string":
        return str(value)
    if metric.type == "bool":
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in ("1", "true", "yes", "y", "on")
    if isinstance(value, str):
        value = value.strip().replace(",", "").rstrip("%")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"value {value!r} is not numeric") from exc
    if metric.scale is not None:
        number *= metric.scale
    if metric.round is not None:
        number = round(number, metric.round)
    if metric.type == "int":
        return int(round(number))
    return number


def display_metric(value: Any, metric: MetricSpec) -> str:
    if value is None:
        return "N/A"
    if metric.format:
        try:
            return metric.format.format(value)
        except Exception:
            pass
    if metric.type == "string":
        return str(value)
    if metric.type == "bool":
        return "是" if value else "否"
    if metric.type == "percent":
        return f"{value:.2f}%"
    if metric.type == "int":
        return f"{int(value):,}"
    if isinstance(value, float):
        if value != 0 and (abs(value) < 1e-3 or abs(value) >= 1e7):
            text = f"{value:.3e}"
        else:
            text = f"{value:,.4g}"
        return f"{text} {metric.unit}".strip()
    return f"{value} {metric.unit}".strip()


def _extract_one(
    spec: ToolSpec,
    metric: MetricSpec,
    outdir: Path,
    results: dict[str, str],
) -> Any:
    source = metric.source
    if source.kind == "constant":
        return source.value
    if source.kind == "custom":
        if not source.handler or source.handler not in CUSTOM_PARSERS:
            raise ValidationError(f"unknown custom parser {source.handler!r}")
        path = _resolve_file(outdir, source.file) if source.file else None
        if path is None:
            raise ValidationError(f"file not found for custom parser: {source.file}")
        return CUSTOM_PARSERS[source.handler](path, source)

    file_ref = source.file
    if not file_ref:
        raise ValidationError("metric source requires a file")
    if file_ref in results:
        path = Path(results[file_ref])
    else:
        path = _resolve_file(outdir, file_ref)
    if path is None:
        raise ValidationError(f"result file not found: {file_ref}")

    if source.kind in ("json", "json_count"):
        try:
            data = json.loads(_read_text(path, source.encoding))
        except json.JSONDecodeError as exc:
            raise ValidationError(f"invalid JSON in {path.name}: {exc}") from exc
        if not source.path:
            raise ValidationError("json metric source requires a path")
        value = _json_get(data, source.path)
        return len(value) if source.kind == "json_count" else value

    if source.kind == "regex":
        if not source.pattern:
            raise ValidationError("regex metric source requires a pattern")
        text = _read_text(path, source.encoding)
        match = re.search(source.pattern, text, re.MULTILINE)
        if not match:
            raise ValidationError(f"pattern not found in {path.name}")
        try:
            return match.group(source.group)
        except (IndexError, KeyError) as exc:
            raise ValidationError(
                f"regex group {source.group!r} missing in {path.name}"
            ) from exc

    if source.kind == "tsv":
        delimiter = source.delimiter
        with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = list(csv.reader(handle, delimiter=delimiter))
        if not reader:
            raise ValidationError(f"empty table: {path.name}")
        header = reader[0]
        if not source.column or source.column not in header:
            raise ValidationError(f"column {source.column!r} not found in {path.name}")
        column = header.index(source.column)
        data_rows = reader[1:]
        if source.row >= len(data_rows):
            raise ValidationError(f"row {source.row} out of range in {path.name}")
        row = data_rows[source.row]
        if column >= len(row):
            raise ValidationError(f"column {source.column!r} missing in row")
        return row[column]

    if source.kind == "table":
        _header, rows = _read_table(path, source.delimiter)
        selected: list[dict[str, str]] = []
        for row in rows:
            if source.where:
                names = {}
                for key, value in row.items():
                    number = _maybe_number(value)
                    names[key] = number
                if not safe_eval(source.where, names):
                    continue
            selected.append(row)
        if source.aggregate == "count":
            return len(selected)
        if source.aggregate == "fraction":
            return len(selected) / len(rows) if rows else 0.0
        if not source.column:
            raise ValidationError("table aggregate requires a column")
        values = []
        for row in selected:
            value = row.get(source.column)
            if value is None or value == "":
                continue
            values.append(float(value))
        if not values:
            raise ValidationError(f"no numeric values in column {source.column!r}")
        if source.aggregate == "sum":
            return sum(values)
        if source.aggregate == "mean":
            return sum(values) / len(values)
        if source.aggregate == "min":
            return min(values)
        if source.aggregate == "max":
            return max(values)
        raise ValidationError(f"unsupported aggregate {source.aggregate!r}")

    if source.kind == "files":
        pattern = source.file or "*"
        matches = globlib.glob(str(outdir / pattern), recursive=True)
        if source.aggregate == "count":
            return len(matches)
        total = sum(Path(m).stat().st_size for m in matches if Path(m).is_file())
        return total

    raise ValidationError(f"unsupported metric source kind {source.kind!r}")


def _maybe_number(value: Any) -> Any:
    if value is None or isinstance(value, (int, float, bool)):
        return value
    text = str(value).strip().replace(",", "")
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return value


def extract_metrics(
    spec: ToolSpec,
    records: list[ResultRecord],
    outdir: Path,
) -> list[MetricResult]:
    results = _result_map(records)
    metrics: list[MetricResult] = []
    for metric in spec.metrics:
        try:
            raw = _extract_one(spec, metric, outdir, results)
            value = _cast(raw, metric)
            metrics.append(
                MetricResult(
                    id=metric.id,
                    label=metric.label,
                    value=value,
                    display=display_metric(value, metric),
                    unit=metric.unit,
                    reference=metric.reference,
                    required=metric.required,
                )
            )
        except Exception as exc:
            metrics.append(
                MetricResult(
                    id=metric.id,
                    label=metric.label,
                    value=None,
                    display="N/A",
                    unit=metric.unit,
                    reference=metric.reference,
                    error=str(exc),
                    required=metric.required,
                )
            )
    return metrics


def preview_result(path: str, rows: int = 10, columns: list[str] | None = None) -> dict[str, Any]:
    """Return a small table preview for CSV/TSV results."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix not in (".csv", ".tsv", ".txt"):
        return {"columns": [], "rows": [], "note": f"不支持预览 {suffix or '该格式'}"}
    delimiter = "," if suffix == ".csv" else "\t"
    try:
        header, data = _read_table(file_path, delimiter)
    except Exception as exc:
        return {"columns": [], "rows": [], "note": str(exc)}
    if columns:
        header = [c for c in header if c in columns]
    preview_rows = []
    for row in data[:rows]:
        preview_rows.append({key: row.get(key, "") for key in header})
    return {"columns": header, "rows": preview_rows, "note": ""}
