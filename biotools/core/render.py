"""Template rendering, parameter coercion and output path resolution."""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

from .errors import SpecError, ValidationError
from .models import ParamSpec, ParamType, ToolSpec

_PLACEHOLDER = re.compile(r"\{\{|\}\}|\{([^{}]+)\}")


def iter_placeholders(template: str) -> Iterator[str]:
    """Yield placeholder names, ignoring ``{{`` / ``}}`` escapes."""
    for match in _PLACEHOLDER.finditer(template):
        if match.group(1) is not None:
            name = match.group(1).strip()
            if name:
                yield name


def _r_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def quote_value(value: Any, lang: str = "shell") -> str:
    text = str(value)
    if lang == "shell":
        return shlex.quote(text)
    if lang == "R":
        return _r_quote(text)
    if lang == "python":
        return repr(text)
    if lang == "bash":
        return shlex.quote(text)
    return text


def format_param_value(value: Any, *, mode: str, lang: str) -> str:
    """Format an explicitly referenced value.

    Numbers and booleans stay unquoted; strings/paths are quoted for the target
    language.  Use ``{raw:...}`` to bypass quoting.
    """
    if value is None:
        return ""
    if mode == "path":
        if isinstance(value, (list, tuple)):
            return "/".join(str(item) for item in value)
        return str(value)
    if isinstance(value, bool):
        if mode == "command":
            return "true" if value else "false"
        if lang == "python":
            return "True" if value else "False"
        if lang == "R":
            return "TRUE" if value else "FALSE"
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return " ".join(
            format_param_value(item, mode=mode, lang=lang) for item in value
        )
    if mode == "command":
        return shlex.quote(str(value))
    return quote_value(str(value), lang)


def _flag_value(value: Any, flag: str, style: str, lang: str) -> list[str]:
    if value is None or value == "" or value is False:
        return []
    if style == "flag":
        return [flag]
    if style == "raw":
        return [str(value)] if value is not True else []
    values = value if isinstance(value, (list, tuple)) else [value]
    out: list[str] = []
    for item in values:
        if item is None or item == "" or item is False:
            continue
        if isinstance(item, bool):
            if item:
                out.append(flag)
            continue
        if style == "repeat":
            out.extend([flag, quote_value(item, lang)])
        else:
            out.extend([flag, quote_value(item, lang)])
    return out


def build_flags(spec: ToolSpec, values: dict[str, Any], *, lang: str = "shell") -> str:
    parts: list[str] = []
    for param in spec.params:
        if param.exclude_from_flags or not param.flag:
            continue
        value = values.get(param.name, param.default)
        parts.extend(_flag_value(value, param.flag, param.style, lang))
    return " ".join(parts)


@dataclass
class RenderContext:
    inputs: dict[str, Any] = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    outdir: str = ""
    workdir: str = ""
    sample: str = "sample"
    run_id: str = "run"
    script_lang: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def value(self, name: str) -> Any:
        if name in ("outdir", "workdir", "sample", "run_id"):
            return getattr(self, name)
        if name in self.extra:
            return self.extra[name]
        if "." in name:
            root, key = name.split(".", 1)
            mapping = {
                "inputs": self.inputs,
                "outputs": self.outputs,
                "params": self.params,
            }.get(root)
            if mapping is not None:
                if key not in mapping:
                    if root in ("inputs", "params"):
                        # Optional slots may be omitted by programmatic callers.
                        return None
                    raise SpecError(f"unknown template reference: {{{name}}}")
                return mapping[key]
        raise SpecError(f"unknown template reference: {{{name}}}")


def render_template(template: str, ctx: RenderContext, *, mode: str = "command") -> str:
    """Render a command/script template.

    ``mode=command`` shells-quotes path values and uses raw numbers.  ``mode=script``
    quotes according to ``ctx.script_lang``.
    """
    lang = ctx.script_lang or "shell"

    def replace(match: re.Match[str]) -> str:
        if match.group(0) == "{{":
            return "{"
        if match.group(0) == "}}":
            return "}"
        raw_name = (match.group(1) or "").strip()
        if not raw_name:
            return ""
        if raw_name == "flags":
            if mode != "command":
                return build_flags_for_script(ctx)
            return build_flags_for_ctx(ctx)
        forced_quote = False
        if raw_name.startswith("q:"):
            forced_quote = True
            raw_name = raw_name[2:].strip()
        if raw_name.startswith("raw:"):
            value = ctx.value(raw_name[4:].strip())
            return _join_raw(value)
        value = ctx.value(raw_name)
        if forced_quote:
            if value is None:
                return "''"
            if isinstance(value, (list, tuple)):
                return " ".join(quote_value(v, lang) for v in value)
            return quote_value(value, lang)
        return format_param_value(value, mode=mode, lang=lang)

    return _PLACEHOLDER.sub(replace, template)


def _join_raw(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        return " ".join(str(item) for item in value)
    return str(value)


def build_flags_for_ctx(ctx: RenderContext) -> str:
    # The spec is attached to the context by the runner; this keeps build_flags
    # callable from the template engine without another argument.
    spec = ctx.extra.get("_spec")
    if not isinstance(spec, ToolSpec):
        return ""
    lang = "shell" if ctx.script_lang is None else ctx.script_lang
    return build_flags(spec, ctx.params, lang=lang)


def build_flags_for_script(ctx: RenderContext) -> str:
    return build_flags_for_ctx(ctx)


def coerce_value(param: ParamSpec, value: Any) -> Any:
    if value is None:
        return None
    try:
        if param.type == ParamType.INT:
            if isinstance(value, bool):
                raise ValueError("boolean is not an integer")
            return int(value)
        if param.type == ParamType.FLOAT:
            if isinstance(value, bool):
                raise ValueError("boolean is not a float")
            return float(value)
        if param.type == ParamType.BOOL:
            if isinstance(value, bool):
                return value
            lowered = str(value).strip().lower()
            if lowered in ("1", "true", "yes", "y", "on"):
                return True
            if lowered in ("0", "false", "no", "n", "off"):
                return False
            raise ValueError("expected true/false")
        if param.type == ParamType.ENUM:
            text = str(value)
            if text not in param.choices:
                raise ValueError(f"expected one of {param.choices}")
            return text
        return str(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"parameter {param.name!r}={value!r}: {exc}"
        ) from exc


def coerce_params(spec: ToolSpec, raw: dict[str, Any]) -> dict[str, Any]:
    params: dict[str, Any] = {}
    known = {p.name for p in spec.params}
    unknown = set(raw) - known
    if unknown:
        raise ValidationError(
            f"{spec.id}: unknown parameters {sorted(unknown)}; "
            f"available: {sorted(known)}"
        )
    for param in spec.params:
        if param.name in raw:
            value = raw[param.name]
        else:
            value = param.default
        if value is None:
            if param.required:
                raise ValidationError(f"{spec.id}: missing required parameter {param.name!r}")
            params[param.name] = None
            continue
        if param.type in (ParamType.BOOL, ParamType.INT, ParamType.FLOAT, ParamType.ENUM):
            value = coerce_value(param, value)
        else:
            value = str(value)
        if param.minimum is not None and isinstance(value, (int, float)) and value < param.minimum:
            raise ValidationError(f"{param.name}={value} is below minimum {param.minimum}")
        if param.maximum is not None and isinstance(value, (int, float)) and value > param.maximum:
            raise ValidationError(f"{param.name}={value} is above maximum {param.maximum}")
        params[param.name] = value
    return params


def coerce_inputs(
    spec: ToolSpec,
    raw: dict[str, Any],
    *,
    check_exists: bool = True,
) -> dict[str, Any]:
    values: dict[str, Any] = {}
    known = {slot.name for slot in spec.inputs}
    unknown = set(raw) - known
    if unknown:
        raise ValidationError(
            f"{spec.id}: unknown inputs {sorted(unknown)}; available: {sorted(known)}"
        )
    for slot in spec.inputs:
        value = raw.get(slot.name, slot.default)
        if value is None or value == "":
            if slot.required:
                raise ValidationError(f"{spec.id}: missing required input {slot.name!r}")
            values[slot.name] = None
            continue
        if slot.type == "files":
            items = value if isinstance(value, (list, tuple)) else [value]
            items = [str(item) for item in items if str(item)]
            if not items and slot.required:
                raise ValidationError(f"{spec.id}: input {slot.name!r} is empty")
            if check_exists:
                for item in items:
                    if not Path(item).expanduser().exists():
                        raise ValidationError(f"input file not found: {item}")
            values[slot.name] = [str(Path(item).expanduser()) for item in items]
        elif slot.type == "dir":
            path = Path(str(value)).expanduser()
            if check_exists and not path.is_dir():
                raise ValidationError(f"input directory not found: {path}")
            values[slot.name] = str(path)
        elif slot.type == "file":
            path = Path(str(value)).expanduser()
            if check_exists and not path.is_file():
                raise ValidationError(f"input file not found: {path}")
            values[slot.name] = str(path)
        else:
            values[slot.name] = value
    return values


def render_output_paths(spec: ToolSpec, ctx: RenderContext) -> dict[str, str]:
    """Render output paths without shell quoting; relative paths stay relative."""
    paths: dict[str, str] = {}
    for out in spec.outputs:
        if not out.path:
            raise SpecError(f"{spec.id}: output {out.name!r} has no path")
        rendered = render_template(out.path, ctx, mode="path")
        if ".." in Path(rendered).parts:
            raise SpecError(f"{spec.id}: output path may not contain '..': {rendered}")
        paths[out.name] = rendered
    return paths


def resolve_output_path(outdir: Path | str, rendered: str) -> Path | str:
    path = Path(rendered)
    if path.is_absolute():
        return path
    return Path(outdir) / path


def _join_output_path(outdir: str, rendered: str) -> str:
    """Make an output path absolute for command rendering.

    Relative output paths are relative to the run's output directory, not the
    process cwd.  Both local (Windows/POSIX) and remote POSIX paths are handled.
    """
    if rendered.startswith(("/", "~")) or re.match(r"^[A-Za-z]:[\\/]", rendered):
        return rendered
    separator = "\\" if "\\" in outdir and re.match(r"^[A-Za-z]:", outdir) else "/"
    return outdir.rstrip("/\\") + separator + rendered


def make_context(
    spec: ToolSpec,
    inputs: dict[str, Any],
    params: dict[str, Any],
    *,
    outdir: str,
    workdir: str,
    sample: str,
    run_id: str,
    script_lang: str | None = None,
) -> RenderContext:
    ctx = RenderContext(
        inputs=inputs,
        params=params,
        outdir=outdir,
        workdir=workdir,
        sample=sample,
        run_id=run_id,
        script_lang=script_lang,
        extra={"_spec": spec},
    )
    ctx.outputs = {
        name: _join_output_path(outdir, path)
        for name, path in render_output_paths(spec, ctx).items()
    }
    return ctx


def validate_templates(spec: ToolSpec) -> list[str]:
    """Validate placeholder references in all templates.  Returns warnings."""
    issues: list[str] = []
    known_inputs = {slot.name for slot in spec.inputs}
    known_outputs = {slot.name for slot in spec.outputs}
    known_params = {p.name for p in spec.params}
    fixed = {"outdir", "workdir", "sample", "run_id", "flags"}

    def check(template: str, where: str) -> None:
        for name in iter_placeholders(template):
            if name.startswith("raw:"):
                name = name[4:].strip()
            elif name.startswith("q:"):
                name = name[2:].strip()
            if name in fixed:
                continue
            if "." not in name:
                issues.append(f"{where}: unknown placeholder {{{name}}}")
                continue
            root, key = name.split(".", 1)
            target = {"inputs": known_inputs, "outputs": known_outputs, "params": known_params}.get(root)
            if target is None:
                issues.append(f"{where}: unknown placeholder root {{{name}}}")
            elif key not in target:
                issues.append(f"{where}: unknown {root} slot {{{name}}}")

    if spec.execution.command:
        check(spec.execution.command, "execution.command")
    if spec.execution.script:
        check(spec.execution.script, "execution.script")
    for index, post in enumerate(spec.execution.post_commands):
        check(post, f"execution.post_commands[{index}]")
    for out in spec.outputs:
        if out.path:
            check(out.path, f"outputs.{out.name}.path")
    return issues
