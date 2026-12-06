"""Static scanner for Tailwind CSS configs, CSS variables, and TSX components."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = {"node_modules", ".next", ".git", "dist", "build", "out", "__pycache__", ".venv"}

CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+);")
THEME_BLOCK_RE = re.compile(r"@theme(?:\s+inline)?\s*\{([^}]*)\}", re.DOTALL)
TW_BLOCK_RE = {
    "colors": re.compile(r"colors\s*:\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", re.DOTALL),
    "fontFamily": re.compile(r"fontFamily\s*:\s*\{([^{}]*)\}", re.DOTALL),
    "borderRadius": re.compile(r"borderRadius\s*:\s*\{([^{}]*)\}", re.DOTALL),
    "spacing": re.compile(r"spacing\s*:\s*\{([^{}]*)\}", re.DOTALL),
}
KV_PAIR_RE = re.compile(r"""['"]?([a-zA-Z0-9_.-]+)['"]?\s*:\s*(['"`][^'"`]+['"`]|\[[^\]]+\])""")
NESTED_KV_RE = re.compile(r"""['"]?([a-zA-Z0-9_-]+)['"]?\s*:\s*\{([^{}]*)\}""", re.DOTALL)

EXPORT_COMPONENT_RE = re.compile(
    r"export\s+(?:default\s+)?(?:function|const)\s+([A-Z][A-Za-z0-9_]*)\b"
)
PROPS_TYPE_RE = re.compile(
    r"(?:interface|type)\s+([A-Z][A-Za-z0-9_]*Props)\s*(?:=\s*)?\{([^}]*)\}", re.DOTALL
)
CLASSNAME_RE = re.compile(r"""className\s*=\s*["'`]([^"'`]+)["'`]""")


@dataclass
class ComponentSignature:
    """Extracted UI component metadata."""

    name: str
    file_path: str
    props: list[str] = field(default_factory=list)
    sample_classes: list[str] = field(default_factory=list)


@dataclass
class DesignTokens:
    """Aggregated design tokens extracted from a frontend workspace."""

    project_name: str
    colors: dict[str, str] = field(default_factory=dict)
    css_variables: dict[str, str] = field(default_factory=dict)
    fonts: dict[str, str] = field(default_factory=dict)
    radii: dict[str, str] = field(default_factory=dict)
    spacing: dict[str, str] = field(default_factory=dict)
    components: list[ComponentSignature] = field(default_factory=list)
    scanned_files: list[str] = field(default_factory=list)


def _strip_quotes(raw: str) -> str:
    cleaned = raw.strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ("'", '"', "`"):
        return cleaned[1:-1].strip()
    return cleaned


def _parse_flat_pairs(block: str, prefix: str = "") -> dict[str, str]:
    results: dict[str, str] = {}
    for match in KV_PAIR_RE.finditer(block):
        key = f"{prefix}-{match.group(1)}" if prefix else match.group(1)
        val = _strip_quotes(match.group(2))
        results[key] = val
    return results


def parse_tailwind_config_text(content: str) -> dict[str, dict[str, str]]:
    """Extract colors, fontFamily, borderRadius, and spacing from Tailwind config text."""
    extracted: dict[str, dict[str, str]] = {
        "colors": {},
        "fontFamily": {},
        "borderRadius": {},
        "spacing": {},
    }
    for section, pattern in TW_BLOCK_RE.items():
        match = pattern.search(content)
        if not match:
            continue
        body = match.group(1)
        if section == "colors":
            for nested in NESTED_KV_RE.finditer(body):
                nested_key = nested.group(1)
                extracted["colors"].update(_parse_flat_pairs(nested.group(2), prefix=nested_key))
            body_without_nested = NESTED_KV_RE.sub("", body)
            extracted["colors"].update(_parse_flat_pairs(body_without_nested))
        else:
            extracted[section].update(_parse_flat_pairs(body))
    return extracted


def parse_css_tokens(content: str) -> tuple[dict[str, str], dict[str, str], dict[str, str], dict[str, str]]:
    """Extract CSS custom properties and Tailwind v4 @theme tokens from CSS text."""
    css_vars: dict[str, str] = {}
    colors: dict[str, str] = {}
    fonts: dict[str, str] = {}
    radii: dict[str, str] = {}

    for match in CSS_VAR_RE.finditer(content):
        var_name = match.group(1).strip()
        var_val = match.group(2).strip()
        css_vars[var_name] = var_val
        if var_name.startswith("--color-"):
            colors[var_name.removeprefix("--color-")] = var_val
        elif var_name.startswith("--font-"):
            fonts[var_name.removeprefix("--font-")] = var_val
        elif var_name.startswith("--radius-"):
            radii[var_name.removeprefix("--radius-")] = var_val

    for theme_match in THEME_BLOCK_RE.finditer(content):
        for var_match in CSS_VAR_RE.finditer(theme_match.group(1)):
            name = var_match.group(1).strip()
            val = var_match.group(2).strip()
            css_vars[name] = val
            if name.startswith("--color-"):
                colors[name.removeprefix("--color-")] = val
            elif name.startswith("--font-"):
                fonts[name.removeprefix("--font-")] = val
            elif name.startswith("--radius-"):
                radii[name.removeprefix("--radius-")] = val

    return css_vars, colors, fonts, radii


def parse_component_text(content: str, rel_path: str) -> list[ComponentSignature]:
    """Extract React/Next.js component names, props, and recurring Tailwind classes."""
    names = list(dict.fromkeys(EXPORT_COMPONENT_RE.findall(content)))
    if not names:
        return []

    props_map: dict[str, list[str]] = {}
    for prop_match in PROPS_TYPE_RE.finditer(content):
        prop_type_name = prop_match.group(1)
        raw_fields = prop_match.group(2)
        fields = []
        for line in raw_fields.splitlines():
            line = line.strip().rstrip(";,")
            if not line or line.startswith("//"):
                continue
            field_name = line.split(":")[0].strip().rstrip("?")
            if field_name and re.match(r"^[a-zA-Z0-9_]+$", field_name):
                fields.append(field_name)
        props_map[prop_type_name] = fields

    classes: list[str] = []
    for cls_match in CLASSNAME_RE.finditer(content):
        for token in cls_match.group(1).split():
            if token not in classes and len(classes) < 16:
                classes.append(token)

    signatures: list[ComponentSignature] = []
    for name in names:
        matched_props = props_map.get(f"{name}Props", [])
        if not matched_props and len(names) == 1 and props_map:
            matched_props = next(iter(props_map.values()))
        signatures.append(
            ComponentSignature(
                name=name,
                file_path=rel_path,
                props=matched_props,
                sample_classes=classes[:10],
            )
        )
    return signatures


def _iter_project_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if path.is_file():
            files.append(path)
    return files


def scan_project(project_dir: str | Path) -> DesignTokens:
    """Scan a Next.js / Tailwind project directory and return DesignTokens."""
    root = Path(project_dir).resolve()
    tokens = DesignTokens(project_name=root.name)

    for path in _iter_project_files(root):
        rel_path = path.relative_to(root).as_posix()
        name_lower = path.name.lower()

        if name_lower.startswith("tailwind.config.") and path.suffix in {".ts", ".js", ".mjs", ".cjs"}:
            content = path.read_text(encoding="utf-8", errors="ignore")
            tw = parse_tailwind_config_text(content)
            tokens.colors.update(tw["colors"])
            tokens.fonts.update(tw["fontFamily"])
            tokens.radii.update(tw["borderRadius"])
            tokens.spacing.update(tw["spacing"])
            tokens.scanned_files.append(rel_path)

        elif path.suffix == ".css":
            content = path.read_text(encoding="utf-8", errors="ignore")
            css_vars, css_colors, css_fonts, css_radii = parse_css_tokens(content)
            tokens.css_variables.update(css_vars)
            tokens.colors.update(css_colors)
            tokens.fonts.update(css_fonts)
            tokens.radii.update(css_radii)
            tokens.scanned_files.append(rel_path)

        elif path.suffix in {".tsx", ".jsx"}:
            content = path.read_text(encoding="utf-8", errors="ignore")
            sigs = parse_component_text(content, rel_path)
            if sigs:
                tokens.components.extend(sigs)
                tokens.scanned_files.append(rel_path)

    return tokens
