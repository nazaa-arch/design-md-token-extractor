"use client";

import { useMemo, useState } from "react";
import { extractTokensFromSnippets, renderDesignMarkdown } from "@/lib/extractor";

const SAMPLE_TAILWIND = `export default {
  theme: {
    extend: {
      colors: {
        primary: "#2563eb",
        surface: "#0f172a",
        accent: "#14b8a6",
      },
      fontFamily: {
        sans: ["Inter", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
};`;

const SAMPLE_CSS = `@theme inline {
  --color-brand: #3b82f6;
  --color-danger: #ef4444;
  --radius-card: 0.75rem;
}`;

const SAMPLE_COMPONENT = `interface ActionButtonProps {
  label: string;
  variant?: "primary" | "ghost";
}

export function ActionButton({ label }: ActionButtonProps) {
  return <button className="rounded-lg bg-primary px-4 py-2 text-sm font-medium">{label}</button>;
}`;

export default function HomePage() {
  const [projectName, setProjectName] = useState("acme-nextjs-ui");
  const [tailwindConfig, setTailwindConfig] = useState(SAMPLE_TAILWIND);
  const [globalsCss, setGlobalsCss] = useState(SAMPLE_CSS);
  const [componentSource, setComponentSource] = useState(SAMPLE_COMPONENT);

  const tokens = useMemo(
    () => extractTokensFromSnippets({ projectName, tailwindConfig, globalsCss, componentSource }),
    [projectName, tailwindConfig, globalsCss, componentSource]
  );

  const markdown = useMemo(() => renderDesignMarkdown(tokens), [tokens]);

  return (
    <main style={{ maxWidth: 1120, margin: "0 auto", padding: "32px 20px" }}>
      <h1 style={{ fontSize: 28, marginBottom: 8 }}>DESIGN.md Generator &amp; Tailwind Token Extractor</h1>
      <p style={{ color: "#94a3b8", marginBottom: 24 }}>
        Extract Tailwind tokens, CSS custom properties, and TSX component signatures into a deterministic DESIGN.md contract.
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
        <section style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <label>
            Project Name
            <input
              value={projectName}
              onChange={(e) => setProjectName(e.target.value)}
              style={{ width: "100%", padding: 8, marginTop: 4, background: "#111827", color: "#fff", border: "1px solid #334155" }}
            />
          </label>
          <label>
            tailwind.config.ts
            <textarea
              rows={7}
              value={tailwindConfig}
              onChange={(e) => setTailwindConfig(e.target.value)}
              style={{ width: "100%", padding: 8, marginTop: 4, background: "#111827", color: "#fff", border: "1px solid #334155", fontFamily: "monospace" }}
            />
          </label>
          <label>
            globals.css
            <textarea
              rows={5}
              value={globalsCss}
              onChange={(e) => setGlobalsCss(e.target.value)}
              style={{ width: "100%", padding: 8, marginTop: 4, background: "#111827", color: "#fff", border: "1px solid #334155", fontFamily: "monospace" }}
            />
          </label>
          <label>
            Component TSX
            <textarea
              rows={5}
              value={componentSource}
              onChange={(e) => setComponentSource(e.target.value)}
              style={{ width: "100%", padding: 8, marginTop: 4, background: "#111827", color: "#fff", border: "1px solid #334155", fontFamily: "monospace" }}
            />
          </label>
        </section>

        <section style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div style={{ background: "#111827", border: "1px solid #334155", borderRadius: 8, padding: 16 }}>
            <h2 style={{ marginTop: 0, fontSize: 18 }}>Extracted Color Swatches ({Object.keys(tokens.colors).length})</h2>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
              {Object.entries(tokens.colors).map(([name, hex]) => (
                <div key={name} style={{ display: "flex", alignItems: "center", gap: 8, background: "#1e293b", padding: "6px 10px", borderRadius: 6 }}>
                  <span style={{ width: 16, height: 16, borderRadius: 4, background: hex, display: "inline-block", border: "1px solid #475569" }} />
                  <code style={{ fontSize: 12 }}>{name}: {hex}</code>
                </div>
              ))}
            </div>
          </div>

          <div style={{ background: "#111827", border: "1px solid #334155", borderRadius: 8, padding: 16 }}>
            <h2 style={{ marginTop: 0, fontSize: 18 }}>Generated DESIGN.md</h2>
            <pre style={{ whiteSpace: "pre-wrap", fontSize: 12, color: "#cbd5e1", margin: 0 }}>{markdown}</pre>
          </div>
        </section>
      </div>
    </main>
  );
}
