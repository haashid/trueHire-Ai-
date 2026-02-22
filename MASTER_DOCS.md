# TrueHire: Master System Documentation

TrueHire is a premium, enterprise-grade AI Interview Intelligence platform. It transforms the technical hiring process from a subjective, manual task into a data-driven, highly analytical, and automated workflow.

---

## 🚀 1. Market Proposition & USP

### Market Proposition
The technical hiring process is broken. Interviewers spend hours preparing questions, subjective biases influence hiring decisions, and candidates often misrepresent their skills on resumes. TrueHire provides an **"AI Co-Pilot for Hiring Managers,"** sitting alongside the interviewer to actively listen, score, and analyze the candidate in real-time.

### Unique Selling Propositions (USP)
1. **Passive Real-Time Evaluation**: Unlike other platforms that require typing or manual scoring, TrueHire uses continuous voice transcription (Web Speech API) and auto-detects the speaker using advanced heuristics. It analyzes answers as they are spoken.
2. **Aggressive Bluff Detection**: The system cross-references spoken answers with parsed resume claims in real-time, instantly surfacing "Contradiction Alerts" if a candidate contradicts their own CV.
3. **Multi-Agent Architecture**: TrueHire doesn't rely on a single monolithic prompt. It uses a swarm of specialized AI agents (Parser, Generator, Scorer, Verdict Engine) that debate and handle distinct parts of the intelligence pipeline.

---

## 🧠 2. Models Used

- **LLM Core**: `mistral-large-latest` (Mistral AI)
    - Chosen for its exceptional analytical reasoning, fast inference speed, and deep understanding of technical/coding concepts.
- **Speech-to-Text**: Native Browser `Web Speech API` (Chrome/Edge)
    - Chosen for zero-latency, client-side continuous transcription. Debounced with a 1.5s silence flush for optimal sentence boundary detection.
- **Document Parsing**: `PyMuPDF` (PDFs) and `python-docx` (Word Docs)

---

## 🤖 3. The 4-Agent Swarm

The system is powered by 4 specialized LLM roles:

| Agent | Name | Role & Responsibility |
|-------|------|------------------------|
| **Agent 1** | **Resume Parser** | Ingests the Resume and Job Description. Extracts skills, calculates a 0-100 `fitScore` (Technical, Experience, Domain, Cultural), and identifies "Red Flags" (suspicious claims). |
| **Agent 2** | **Question Generator** | Reads Agent 1's output. Generates exactly 5-6 highly targeted interview questions mapped to T1 (Verification), T2 (Applied), and T3 (Deep Expertise) levels. |
| **Agent 3** | **Live Scorer** | Listens to the live transcript. Scores individual answers (0-100), calculates "Bluff Risk" (LOW/MED/HIGH), detects contradictions with the resume, and suggests live follow-up questions. |
| **Agent 4** | **Verdict Engine** | Consumes the entire transcript, all scores, and red flags. Emits a final **HIRE** or **NO-HIRE** decision, complete with a structured debate log and risk summary. |

---

## 📐 4. Architectural Diagrams

### A. High-Level System Architecture
```mermaid
graph TD
    subgraph Frontend [Next.js 15 Client]
        UI[Glassmorphism UI]
        Audio[Web Speech API]
        Storage[SessionStorage]
    end

    subgraph Backend [FastAPI Server]
        A1[Agent 1: Parser]
        A2[Agent 2: Generator]
        A3[Agent 3: Scorer]
        A4[Agent 4: Verdict]
    end

    Model((Mistral Large API))

    UI -- File Uploads --> A1
    A1 -- Intel Brief --> A2
    A2 -- Question Bank --> UI
    
    Audio -- Streams Text --> A3
    A3 -- Live Scores & Followups --> UI
    
    UI -- Full Transcript & Scores --> A4
    A4 -- Final Decision --> UI

    A1 --> Model
    A2 --> Model
    A3 --> Model
    A4 --> Model
```

### B. Live Interview Data Flow
```mermaid
sequenceDiagram
    participant Speaker
    participant WebSpeech as Web Speech API
    participant UI as React Frontend
    participant A3 as Agent 3 (Backend)
    participant Model as Mistral LLM

    Speaker->>WebSpeech: Speaks (Interim Audio)
    WebSpeech->>UI: Interim Transcript Event
    Speaker->>WebSpeech: Pauses (1.5s Silence)
    WebSpeech->>UI: Final Transcript Event
    UI->>UI: inferSpeaker() Heuristic (Panelist/Candidate)
    UI->>A3: POST /score (Candidate Answer + Resume Data)
    A3->>Model: Prompts for Score & Bluff check
    Model-->>A3: JSON (Score, Bluff, Contradiction)
    A3-->>UI: Live Update (Confidence Ring, Bluff Bar, Alert)
```

---

## 🎨 5. UI/UX Design & Creativity

The design philosophy is **"Bloomberg Terminal meets Linear."**
- **Aesthetic**: Deep dark mode, high-contrast neon accents, multi-layered glassmorphism (`backdrop-filter: blur`), removing the typical generic white-box SaaS look.
- **Micro-interactions**: 
  - `PulseRing`: A glowing ripple effect indicating the microphone is actively listening.
  - `Waveform`: CSS-animated audio bars that react when the Agent is ON.
  - SVG-based **Fit Gauges** and **Skill Radar Charts** mapped to a neon green/yellow/red alerting system.
- **Zero-Friction Inputs**: No typing required during the core loop. File drop zones handle initial inputs, and voice handles the interview.
- **Icons**: Custom robust SVG paths used exclusively. **Zero emojis** to maintain an enterprise feel.

---

## 📥 6. Inputs & Outputs

### Phase 1: Upload (`/`)
- **Inputs**: Resume file (PDF/DOCX), Job Description file.
- **Outputs**: Parsed text streams sent to Backend.

### Phase 2: PreBrief (`/prebrief`)
- **Inputs**: Agent 1 & 2 JSON responses.
- **Outputs**: 
  - 0-100 Fit Score Arc Gauge.
  - 4-Bar Fit Breakdown.
  - Red Flag Alert Badges.

### Phase 3: Live Interview (`/interview`)
- **Inputs**: Continuous microphone audio streamed to text via browser.
- **Outputs**: 
  - Real-time chat bubbles (Left: Panelist, Right: Candidate).
  - Live Depth Score (Donut Ring).
  - Bluff Risk (Horizontal Bar).
  - Contradiction pop-up alerts.

### Phase 4: Verdict (`/verdict`)
- **Inputs**: The accumulated `evaluations` map, full `transcript`, and initial `analysisData`.
- **Outputs**: 
  - Giant HIRE / NO-HIRE stamp.
  - Agent Debate Cards layout.
  - Final summary metrics.
