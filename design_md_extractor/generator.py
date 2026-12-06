"""Render extracted design tokens into agent-ready DESIGN.md and JSON."""

from __future__ import annotations

import json
import re
from dataclasses import asdict

from .scanner import DesignTokens


def _infer_color_role(name: str) -> str:
    lower = name.lower()
    if any(k in lower for k in ("primary", "brand", "accent")):
        return "Primary brand / CTA emphasis"
    if any(k in lower for k in ("bg", "background", "surface", "canvas")):
        return "Surface & layout background"
    if any(k in lower for k in ("fg", "foreground", "text", "ink", "muted")):
        return "Typography & foreground contrast"
    if any(k in lower for k in ("danger", "error", "destructive")):
        return "Error & destructive action state"
    if any(k in lower for k in ("success", "ok", "positive")):
        return "Positive / validation state"
    if any(k in lower for k in ("warn", "amber", "caution")):
        return "Warning / attention state"
    if "border" in lower or "ring" in lower:
        return "Borders, dividers & focus rings"
    return "Semantic / utility token"


def generate_design_md(tokens: DesignTokens) -> str:
    """Generate a structured DESIGN.md specification for AI coding agents."""
    lines: list[str] = [
        f"# DESIGN.md — {tokens.project_name}",
        "",
        "> Auto-generated design system contract for AI coding agents. Preserve these tokens and component conventions instead of hardcoding arbitrary styles.",
        "",
        "## 1. Color Tokens",
        "",
    ]

    if tokens.colors:
        lines.extend(["| Token | Value | Semantic Role |", "| --- | --- | --- |"])
        for name, value in sorted(tokens.colors.items()):
            lines.append(f"| `{name}` | `{value}` | {_infer_color_role(name)} |")
    else:
        lines.append("_No Tailwind color tokens detected. Add entries under `theme.extend.colors` or `@theme`._")

    lines.extend(["", "## 2. CSS Custom Properties", ""])
    if tokens.css_variables:
        lines.extend(["| Variable | Value |", "| --- | --- |"])
        for var_name, value in sorted(tokens.css_variables.items()):
            lines.append(f"| `{var_name}` | `{value}` |")
    else:
        lines.append("_No CSS custom properties found._")

    lines.extend(["", "## 3. Typography & Radii", ""])
    if tokens.fonts:
        lines.append("### Font Families")
        for font_name, font_val in sorted(tokens.fonts.items()):
            lines.append(f"- **`{font_name}`**: `{font_val}`")
        lines.append("")
    if tokens.radii:
        lines.append("### Border Radii")
        for radius_name, radius_val in sorted(tokens.radii.items()):
            lines.append(f"- **`{radius_name}`**: `{radius_val}`")
        lines.append("")
    if tokens.spacing:
        lines.append("### Spacing Scale")
        for space_name, space_val in sorted(tokens.spacing.items()):
            lines.append(f"- **`{space_name}`**: `{space_val}`")
        lines.append("")
    if not (tokens.fonts or tokens.radii or tokens.spacing):
        lines.append("_Using default Tailwind typography, radius, and spacing scales._")
        lines.append("")

    lines.extend(["## 4. Component Inventory", ""])
    if tokens.components:
        lines.extend(["| Component | Source | Props | Utility Patterns |", "| --- | --- | --- | --- |"])
        for comp in tokens.components:
            props_str = ", ".join(f"`{p}`" for p in comp.props) if comp.props else "—"
            cls_str = ", ".join(f"`{c}`" for c in comp.sample_classes[:6]) if comp.sample_classes else "—"
            lines.append(f"| `{comp.name}` | `{comp.file_path}` | {props_str} | {cls_str} |")
    else:
        lines.append("_No React/Next.js components detected._")

    lines.extend(
        [
            "",
            "## 5. Agent Implementation Guardrails",
            "",
            "- **DO** reference semantic tokens (`bg-primary`, `text-foreground`, `var(--...)`) rather than raw hex codes.",
            "- **DO** reuse existing components listed in Section 4 before introducing duplicate UI primitives.",
            "- **DO NOT** introduce unapproved font families or arbitrary border-radius values outside the token scale.",
            "",
        ]
    )
    return "\n".join(lines)


def check_design_md_drift(tokens: DesignTokens, existing_markdown: str) -> dict[str, list[str]]:
    """Compare extracted tokens & components against an existing DESIGN.md."""
    missing_colors = [
        name for name in sorted(tokens.colors) if not re.search(rf"`{re.escape(name)}`", existing_markdown)
    ]
    missing_components = [
        comp.name
        for comp in tokens.components
        if not re.search(rf"`{re.escape(comp.name)}`", existing_markdown)
    ]
    missing_vars = [
        var for var in sorted(tokens.css_variables) if not re.search(rf"`{re.escape(var)}`", existing_markdown)
    ]
    return {
        "missing_colors": missing_colors,
        "missing_components": missing_components,
        "missing_css_variables": missing_vars,
    }


def to_json_report(tokens: DesignTokens) -> str:
    """Serialize DesignTokens to formatted JSON."""
    return json.dumps(asdict(tokens), indent=2)
