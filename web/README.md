# AutoOps DevOps Showcase Dashboard

A production-quality, responsive engineering showcase website for **AutoOps — CI/CD, Infrastructure as Code & Observability Platform**.

Developed by **Sharique**.

---

## 1. Overview

The AutoOps Showcase Website communicates the architecture, automation workflows, container security controls, observability capabilities, six development milestones, and verification evidence of the AutoOps platform.

The interface follows the **Tomorrow Editorial Orchid & Electric Tangerine** design system:
- Pastel Orchid canvas (`#E0A8D7`) paired with Deep Aubergine ink (`#30013A`, `#23022B` terminal blocks)
- Electric Tangerine primary focal accents (`#F25D17`)
- Editorial typography (**Anton / Bebas Neue** display headings, **Plus Jakarta Sans** copy, **JetBrains Mono** code & telemetry)
- Interactive usability features: `Cmd+K` / `Ctrl+K` quick search palette (`QuickSearchModal`), one-click automated 7-layer demonstration & downloadable `.md` audit report (`QuickDemoModal`), inline Markdown report reader (`DocumentationGrid`), quick-jump navigation pills, and accessible focus states / `prefers-reduced-motion` support
- Factual engineering transparency: explicit `PASS` / `NOT RUN` classification separating verified local runs from remote GitHub Actions execution

---

## 2. Technology Stack

- **Framework**: React 18 + TypeScript (Strict Mode)
- **Bundler & Dev Server**: Vite 6
- **Icons**: Lucide React
- **Styling**: Custom CSS Design Tokens (`tokens.css`) & Global Styles (`global.css`) without heavy UI framework overhead
- **Deployment Target**: Static single-page application (SPA) output in `web/dist/`

---

## 3. Directory Layout

```text
web/
├── index.html                        # HTML entry point with typography imports
├── package.json                      # Dependencies and npm scripts (dev, build, preview, typecheck)
├── package-lock.json                 # Locked frontend dependency graph
├── tsconfig.json                     # TypeScript strict compiler configuration
├── vite.config.ts                    # Vite server config (port 5173, --host support)
├── README.md                         # Frontend documentation
├── public/
│   ├── favicon.svg                   # Custom geometric infrastructure favicon
│   └── docs/                         # Static copies of README, HOW_TO_USE & engineering reports
└── src/
    ├── main.tsx                      # Application mount point
    ├── App.tsx                       # Top-level layout & QuickDemoModal coordination
    ├── context/
    │   └── ThemeContext.tsx          # Editorial Tomorrow theme context
    ├── types/
    │   └── index.ts                  # TypeScript domain interfaces
    ├── styles/
    │   ├── tokens.css                # Orchid / Aubergine / Tangerine & typography tokens
    │   └── global.css                # Resets, utilities, accessibility focus rings, responsive grids
    ├── data/
    │   └── projectData.ts            # Evidence-grounded architecture, milestone & QA data
    └── components/
        ├── Navbar.tsx                # Navigation bar, Quick Demo pill, Cmd+K trigger, mobile drawer
        ├── HeroSection.tsx           # Display headline, Quick Demo CTA, quick-jump bar & baseline hash
        ├── ArchitectureSvg.tsx       # Custom SVG architectural topology diagram
        ├── MetricsGrid.tsx           # 4 core metric summary cards
        ├── ArchitectureSection.tsx   # Interactive component inspector & ownership matrix
        ├── PipelineSection.tsx       # 7-step horizontal workflow (CI vs. Local)
        ├── MonitoringPanel.tsx       # Observability panel, probes & recovery walkthrough
        ├── SecuritySection.tsx       # CIS container hardening controls & risk disclosure
        ├── MilestoneTimeline.tsx     # 6-milestone lifecycle with expandable deliverables
        ├── VerificationTable.tsx     # Filterable QA acceptance matrix (PASS / NOT RUN)
        ├── DocumentationGrid.tsx     # Interactive Markdown report viewer & safe command copier
        ├── QuickDemoModal.tsx        # Single-click automated 7-layer demo runner & report exporter
        ├── QuickSearchModal.tsx      # Cmd+K / Ctrl+K command & documentation search palette
        ├── BackToTop.tsx             # Floating scroll-to-top control
        └── Footer.tsx                # Platform metadata, tech chips, attribution
```

---

## 4. Getting Started

### Prerequisites
- Node.js `v18+` (or `v24+`)
- npm `v9+`

### Installation
From the root repository directory:
```bash
make web-install
# Or directly inside web/:
cd web && npm install
```

### Development Server
Starts the local development server on `http://localhost:5173`:
```bash
make web-dev
# Or directly inside web/:
cd web && npm run dev -- --host
```

### Type Checking & Production Build
Type-checks with `tsc --noEmit` and bundles static assets into `web/dist/`:
```bash
npm --prefix web run typecheck
make web-build
# Or directly inside web/:
cd web && npm run build
```

### Preview Static Build
Locally previews the built static bundle on `http://localhost:4173`:
```bash
make web-preview
# Or directly inside web/:
cd web && npm run preview
```

---

## 5. Architectural Alignment & Safety

- **Port Isolation**: Runs on port `5173` (preview `4173`), avoiding collision with Apache (`80`), FastAPI (`5000`), and Nagios (`8080`).
- **Zero Secrets**: Contains zero hardcoded passwords, tokens, or `.env` credentials (`HOW_TO_USE.md` and `web/public/docs/HOW_TO_USE.md` reference `.env` keys without plaintext secrets).
- **Evidence & Docs Sync**: Verified by `./scripts/validate_docs.sh` and mirrors repository documentation under `docs/` and root Markdown guides.
