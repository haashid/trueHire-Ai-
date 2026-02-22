# TrueHire — Gemini CLI Instructions

> Always read PROJECT.md first for complete project context.

## Quick Context
- **Project**: TrueHire AI Interview Intelligence — premium SaaS frontend
- **Framework**: Next.js 15 + TailwindCSS + TypeScript
- **Active branch**: `frontend`
- **Dev server**: `cd frontend && npm run dev` (runs on localhost:3000)
- **GSD state**: See `gsd/state.md` for current milestones and todos

## Coding Rules
1. **No emojis** — use SVG icons from `components/Icons.tsx` only
2. **No textarea inputs** — upload screen = file only; interview = voice only
3. **Glass design** — use `.card-glass`, `.glass-dark`, `.glass-accent`, `.glass-green`, `.glass-red` CSS classes
4. **Icons**: import from `@/components/Icons` (IconMic, IconUser, IconZap, etc.)
5. **Fonts**: DM Sans for headings, IBM Plex Sans for body, JetBrains Mono for code/data
6. **Colors**: always use CSS variables (`var(--accent-primary)`, `var(--green)`, `var(--red)`, etc.)
7. **Mock data only**: all AI responses go in `lib/mockData.ts` — no real API calls in v1

## File Map
| What you want to change | File |
|---|---|
| Upload screen | `frontend/app/page.tsx` |
| Pre-interview analysis | `frontend/app/prebrief/page.tsx` |
| Live interview | `frontend/app/interview/page.tsx` |
| Verdict | `frontend/app/verdict/page.tsx` |
| Navigation bar | `frontend/components/Navbar.tsx` |
| CSS / design tokens | `frontend/app/globals.css` |
| Icons | `frontend/components/Icons.tsx` |
| Mock data | `frontend/lib/mockData.ts` |

## GSD Workflow
- Use `/new-project` to start a tracked milestone
- Use `/plan-phase` before implementing a new feature
- Use `/progress` to check current milestone status
- Use `/verify-work` after completing a phase

## Design Principles
- Dark, minimal, sharp, analytical — think Bloomberg Terminal meets Linear
- Every interaction should feel premium: smooth animations, glass blur, subtle glows
- Mobile-responsive but desktop-first (interview screen uses 3-panel layout)
- No placeholders — if content is needed, use realistic mock data

## Current Todos
- [ ] Integrate real Python backend agents (API endpoints TBD by Vineeth)
- [ ] Add navigation guards (redirect to `/` if no upload data in sessionStorage)
- [ ] PreBrief screen polish — ensure scrollReveal animations work
- [ ] Error handling for mic permission denied on interview screen
- [ ] Cross-browser testing (Safari/Firefox fallback for Web Speech API)
- [ ] Accessibility audit (ARIA labels, keyboard navigation)
