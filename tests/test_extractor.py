"""Unit tests for design_md_extractor."""

import json
import tempfile
import unittest
from pathlib import Path

from design_md_extractor import check_design_md_drift, generate_design_md, scan_project
from design_md_extractor.cli import main


class TestDesignMdExtractor(unittest.TestCase):
    def _create_sample_project(self, root: Path) -> None:
        (root / "tailwind.config.ts").write_text(
            """
export default {
  theme: {
    extend: {
      colors: {
        primary: "#2563eb",
        brand: {
          500: "#3b82f6",
          900: "#1e3a8a",
        },
      },
      fontFamily: {
        sans: ["Inter", "sans-serif"],
      },
      borderRadius: {
        card: "0.75rem",
      },
    },
  },
};
""",
            encoding="utf-8",
        )
        src_app = root / "src" / "app"
        src_comp = root / "src" / "components"
        src_app.mkdir(parents=True)
        src_comp.mkdir(parents=True)

        (src_app / "globals.css").write_text(
            """
:root {
  --surface-bg: #0f172a;
}
@theme inline {
  --color-accent: #14b8a6;
  --font-mono: "JetBrains Mono", monospace;
}
""",
            encoding="utf-8",
        )

        (src_comp / "MetricCard.tsx").write_text(
            """
interface MetricCardProps {
  title: string;
  value: number;
  trend?: string;
}

export function MetricCard({ title, value }: MetricCardProps) {
  return (
    <div className="rounded-card bg-primary p-4 text-white shadow-sm">
      <span>{title}</span>
      <strong>{value}</strong>
    </div>
  );
}
""",
            encoding="utf-8",
        )

    def test_scan_and_generate_design_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_project(root)

            tokens = scan_project(root)
            self.assertEqual(tokens.colors["primary"], "#2563eb")
            self.assertEqual(tokens.colors["brand-500"], "#3b82f6")
            self.assertEqual(tokens.colors["accent"], "#14b8a6")
            self.assertEqual(tokens.css_variables["--surface-bg"], "#0f172a")
            self.assertIn("mono", tokens.fonts)
            self.assertEqual(tokens.radii["card"], "0.75rem")
            self.assertEqual(len(tokens.components), 1)
            self.assertEqual(tokens.components[0].name, "MetricCard")
            self.assertEqual(tokens.components[0].props, ["title", "value", "trend"])

            md = generate_design_md(tokens)
            self.assertIn("# DESIGN.md —", md)
            self.assertIn("`brand-500`", md)
            self.assertIn("`MetricCard`", md)

            drift = check_design_md_drift(tokens, md)
            self.assertEqual(drift["missing_colors"], [])
            self.assertEqual(drift["missing_components"], [])

    def test_drift_detection_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_project(root)
            out_md = root / "DESIGN.md"

            exit_code = main(["extract", str(root), "-o", str(out_md)])
            self.assertEqual(exit_code, 0)
            self.assertTrue(out_md.is_file())

            diff_ok = main(["diff", str(root), "--design-md", str(out_md)])
            self.assertEqual(diff_ok, 0)

            stale_md = root / "STALE.md"
            stale_md.write_text("# DESIGN.md\nOnly `primary` is documented.\n", encoding="utf-8")
            diff_fail = main(["diff", str(root), "--design-md", str(stale_md)])
            self.assertEqual(diff_fail, 1)

    def test_json_output_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_sample_project(root)
            out_json = root / "tokens.json"
            exit_code = main(["extract", str(root), "--format", "json", "-o", str(out_json)])
            self.assertEqual(exit_code, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertIn("colors", data)
            self.assertIn("components", data)


if __name__ == "__main__":
    unittest.main()
