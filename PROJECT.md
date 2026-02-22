# TrueHire — AI Interview Intelligence System

## Project Overview
TrueHire is a world-class, premium SaaS AI interview intelligence platform built with Next.js and TailwindCSS. It enables interviewers to upload a candidate's resume and job description, runs multi-agent AI analysis, conducts a live interview with real-time voice transcription, and produces a comprehensive HIRE/NO-HIRE verdict with full reasoning.

## Goals
- Deliver an enterprise-grade, premium dark SaaS UI (inspired by Linear, Vercel, Bloomberg Terminal)
- Implement 4-screen workflow: Upload → Pre-interview Analysis → Live Interview → Verdict
- Real-time voice transcription via Web Speech API (no manual text input)
- Passive AI evaluation: auto-detect which questions are answered, score responses automatically
- Zero backend in v1 — all mock data, frontend-only

## Tech Stack
- **Framework**: Next.js 15 (App Router)
- **Styling**: TailwindCSS + custom CSS (globals.css)
- **Language**: TypeScript
- **Fonts**: DM Sans, IBM Plex Sans, JetBrains Mono
- **Icons**: Custom SVG icon library (components/Icons.tsx) — no emojis

## Design System
- **Theme**: Dark, minimal, sharp, analytical — enterprise grade
- **Colors**: Near-black backgrounds (#0A0A0F), indigo accent (#6366F1), green success (#10B981), red alert (#EF4444)
- **Glass**: Multi-layer glassmorphism — `.card-glass`, `.glass-dark`, `.glass-accent`, `.glass-green`, `.glass-red`
- **Buttons**: `.btn-accent` (gradient indigo), `.btn-ghost` (frosted), `.btn-icon` (icon-only square)
- **Labels**: `.section-label`, `.pill`, `.pill-accent/.pill-green/.pill-red/.pill-yellow`

## Application Screens

### 1. Upload Screen (`/`)
- Two glass drop zones for Resume + Job Description (file only, no textarea)
- FileReader API — supports PDF, DOCX, TXT
- Status log with spinner/checkmarks showing AI agent pipeline
- How It Works agent cards grid

### 2. Pre-interview Analysis (`/prebrief`)
- Candidate intelligence brief from Agent 1
- Tiered question bank (T1/T2/T3) from Agent 2
- Risk flags and red flag summary

### 3. Live Interview (`/interview`)
- Agent ON/OFF toggle with waveform animation + PulseRing indicator
- **Web Speech API** — continuous real-time microphone transcription
- Panelist/Candidate speaker toggle (labels which side gets transcript bubbles)
- Left panel: question reference (auto-highlighted when detected, LIVE/SCORED badges)
- Center: chat-style transcript (Panelist left, Candidate right, flagged entries red border)
- Right panel: live AI analysis — auto-scores candidate answers as they speak
- Passive mode: no manual question selection or evaluate button

### 4. Verdict (`/verdict`)
- Dramatic HIRE/NO-HIRE banner with animated confidence bar
- Skill heatmap (Conceptual/Applied/Deep per skill area)
- Discrepancy log with severity badges
- Agent debate cards (expandable, per-agent icons)
- Interview summary score card

## Project Structure
```
tech-interview/
├── frontend/
│   ├── app/
│   │   ├── globals.css          # Design system + glass utilities
│   │   ├── layout.tsx           # Root layout
│   │   ├── page.tsx             # Upload screen
│   │   ├── prebrief/page.tsx    # Analysis screen
│   │   ├── interview/page.tsx   # Live interview
│   │   └── verdict/page.tsx     # Final verdict
│   ├── components/
│   │   ├── Icons.tsx            # SVG icon library (60+ icons)
│   │   ├── Navbar.tsx           # Step breadcrumb nav
│   │   ├── AnimatedBackground.tsx
│   │   ├── DepthMeter.tsx
│   │   ├── ContradictionAlert.tsx
│   │   └── SeverityBadge.tsx
│   ├── lib/
│   │   └── mockData.ts          # All mock data + types
│   └── hooks/
│       └── useScrollReveal.ts
└── gsd/                         # GSD project state
    ├── state.md
    └── milestones.md
```

## Current Status
- ✅ All 4 screens implemented with premium glass UI
- ✅ SVG icon system (zero emojis)
- ✅ Web Speech API integration for real-time transcription
- ✅ Passive AI evaluation (keyword-based question detection + auto-scoring)
- ✅ Pushed to GitHub — branch: `frontend`
- 🔲 Backend integration (Python AI agents — Vineeth's responsibility)
- 🔲 Real AI model inference (replace mock scoring)
- 🔲 Authentication & multi-user support
- 🔲 Production deployment

## Development Commands
```bash
cd frontend
npm run dev      # Dev server at localhost:3000
npm run build    # Production build
npm run lint     # ESLint
```

## Branch Strategy
- `main` — stable, production-ready
- `frontend` — active frontend development (current)
- Backend code to be merged from separate branch

## Key Decisions
- **No textarea anywhere** — file upload only (upload screen) + voice only (interview screen)
- **Passive listening** — agent auto-detects which question is being answered, no manual mode
- **Mock data** — all AI responses are mocked; backend integration is a separate phase
- **Web Speech API** — requires Chrome or Edge; error shown for unsupported browsers
