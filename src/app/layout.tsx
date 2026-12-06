import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "DESIGN.md Token Extractor",
  description: "Extract Tailwind CSS tokens and Next.js component signatures into DESIGN.md for AI coding agents.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "system-ui, sans-serif", background: "#0b0f19", color: "#e2e8f0" }}>
        {children}
      </body>
    </html>
  );
}
