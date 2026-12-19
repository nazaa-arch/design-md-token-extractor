# design-md-token-extractor

[![CI](https://github.com/nazaa-arch/design-md-token-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/design-md-token-extractor/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

> **DESIGN.md Generator & Tailwind Token Extractor** — Extract Tailwind CSS tokens, CSS custom properties (`@theme` / `:root`), and React/Next.js component signatures into a structured `DESIGN.md` contract so AI coding agents generate consistent UI.

## Tujuan

AI coding agent sering menghasilkan tampilan UI yang tidak konsisten ("AI slop") karena tidak mengetahui token desain dan komponen yang sudah ada di proyek. Proyek ini menyediakan CLI Python (zero-dependency) dan antarmuka studio Next.js/TypeScript untuk mengekstrak token desain serta mendeteksi *design drift* terhadap `DESIGN.md`.

## Fitur Utama

- **Tailwind v3 & v4 Token Extraction**: Membaca `tailwind.config.{ts,js,mjs,cjs}` (`colors`, `fontFamily`, `borderRadius`, `spacing`) dan `@theme` / `:root` pada file `.css`.
- **Component Signature Scanner**: Mengindeks nama komponen React/Next.js yang diekspor, tipe `Props`, dan pola utility class Tailwind yang dipakai.
- **Agent-Ready `DESIGN.md` Generator**: Menghasilkan tabel token warna + peran semantik, tipografi, inventaris komponen, dan *implementation guardrails*.
- **Design Drift Checker (`diff`)**: Memvalidasi apakah `DESIGN.md` masih sinkron dengan kode sumber terbaru.
- **Next.js Studio UI & API Route**: Playground interaktif (`/`) dan endpoint `POST /api/extract` untuk pratinjau langsung di browser.

## Struktur Proyek

```text
design-md-token-extractor/
├── design_md_extractor/   # Scanner, DESIGN.md generator, dan CLI Python (stdlib only)
├── src/                   # Aplikasi Next.js / TypeScript & API /api/extract
├── tests/                 # Unit tests Python (unittest)
├── package.json
├── tsconfig.json
├── LICENSE                # MIT License
└── README.md
```

## Cara Instalasi & Penggunaan

### 1. Python CLI (Zero Dependencies)

Membutuhkan Python 3.10+.

```bash
# Ekstrak token dari proyek Next.js/Tailwind menjadi DESIGN.md
python -m design_md_extractor.cli extract ./path-to-nextjs-project -o DESIGN.md

# Ekspor dalam format JSON
python -m design_md_extractor.cli extract ./path-to-nextjs-project --format json

# Cek drift terhadap DESIGN.md yang sudah ada (exit code 1 jika ada token/komponen baru)
python -m design_md_extractor.cli diff ./path-to-nextjs-project --design-md DESIGN.md
```

### 2. Next.js / TypeScript UI

```bash
npm install
npm run dev
```

Buka `http://localhost:3000` untuk menempelkan `tailwind.config.ts`, `globals.css`, dan komponen TSX secara interaktif.

### 3. Menjalankan Unit Tests

```bash
python -m unittest discover -s tests -v
```

## Lisensi

Proyek ini menggunakan lisensi [MIT](LICENSE).
