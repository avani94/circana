# Circana

> "Your body has patterns. Circana finds them."
>
> *Circa* (Latin: cycle, around) + *Ana* (Sanskrit: upward, toward) — **Cycling upward.**

Circana is an AI-powered women's health companion that goes beyond period tracking. It connects cycle phase, mood, sleep, energy, lab results, and symptoms into a single reasoning engine, then explains what's happening in your body and why. Unlike generic tracking apps, Circana reasons across your personal data to deliver specific, grounded answers, predicts bad days before they happen, and uses lab results to uncover hidden causes behind fatigue, brain fog, and irregular cycles.

## What existing apps do vs. what Circana does

| What existing apps do | What Circana does |
|---|---|
| Calendar-based period tracking | Agentic AI reasons across all your data |
| Generic tips, same for everyone | Answers your actual questions with your context |
| Reactive — tells you after it happens | Predicts bad days 3-4 days in advance |
| Text-only manual logging | Voice + photo multimodal logging |
| No lab results integration | Ingests lab PDFs, tracks biomarker trends |
| No menopause awareness | Predicts perimenopause stage and timeline |

## Core Features

- **Conversational AI Coach** — Ask anything ("why am I always tired on day 22?") and get a cycle-aware, data-grounded answer, not generic advice.
- **Voice Logging** — Hold mic, describe symptoms in natural language. Whisper transcribes, Claude extracts structured data and logs it automatically.
- **Photo Symptom Logging** — Snap a meal, skin, or supplement label photo. Claude Vision extracts relevant data and logs it against your cycle phase.
- **Predictive Alerts** — An ML model trained on personal data predicts low-energy days, PMS clusters, and irregular cycles 3-4 days ahead.
- **Lab Results Ingestion** — Upload a lab PDF or photo. Claude Vision extracts 15+ biomarkers, contextualizes them against cycle phase, and tracks trends.
- **Menopause Prediction** — Tracks perimenopause signals (FSH/AMH trends, cycle variability, symptoms) and estimates stage/timeline with confidence ranges.
- **Pattern Intelligence** — A weekly background job detects cross-variable correlations (e.g. "migraines occur 87% of the time on day 19-21 when sleep is under 6.5 hours") shown as insight cards.

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| AI Reasoning | Claude API + LangGraph | 5-node agentic graph — context load, intent classify, tool call, reason, stream |
| Voice Input | Whisper API (OpenAI) | Transcribe voice logs in real time, feed to symptom extractor |
| Voice Output | ElevenLabs | Natural voice responses for hands-free use |
| Vision / Photos | Claude Vision API | Extract lab values from PDFs/photos, analyze skin and meal photos |
| Cycle Prediction | scikit-learn / LSTM | Trained on personal data — predicts next period, energy dips, PMS clusters |
| Menopause Model | XGBoost / Logistic Reg. | 12-feature classifier — stage detection + timeline estimation with confidence |
| Backend | FastAPI (Python) | REST API + SSE streaming, JWT auth, background jobs, prediction scheduler |
| Mobile Frontend | React Native (Expo) | iOS + Android from one codebase, voice recording, camera, push notifications |
| Database | Supabase (Postgres) | Row-level security, AES-256 encryption at rest, Auth, file storage |
| AI Observability | LangSmith | Every AI call logged — latency, token cost, answer quality scoring |
| Error Monitoring | Sentry | Production error tracking for both backend and mobile app |
| Deployment | Railway (backend) | Auto-deploy from GitHub, managed SSL, environment variables |
| App Distribution | Expo Go / EAS Build | Shareable demo link, production builds for app stores |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full system architecture, database schema, API surface, and LangGraph agent design. See [`docs/ROADMAP.md`](docs/ROADMAP.md) for the 4-week build plan this scaffold follows.

## Repo Layout

```
circana/
├── backend/           FastAPI backend, LangGraph agent, ML models, DB schema
│   ├── app/
│   │   ├── main.py            App entrypoint
│   │   ├── config.py          Settings / env vars
│   │   ├── database.py        Supabase client
│   │   ├── auth/               JWT auth
│   │   ├── models/              Pydantic schemas
│   │   ├── routers/            cycles, logs, chat, labs, menopause, insights
│   │   ├── agent/               LangGraph 5-node agent
│   │   ├── services/            Whisper, Claude Vision, ElevenLabs wrappers
│   │   ├── ml/                  Cycle prediction (LSTM) + menopause model (XGBoost)
│   │   └── db/schema.sql        Postgres schema for Supabase
│   └── tests/
├── mobile/            React Native (Expo) app
│   └── src/
│       ├── screens/            Auth, Chat, Log, Cycle Calendar, Insights, Labs, Menopause
│       ├── components/         VoiceRecorder, PhotoLogger, MessageBubble
│       ├── api/                API client
│       ├── navigation/
│       └── context/            Auth context
├── docs/              Architecture, roadmap, resume kit
└── .github/workflows  CI
```

## Getting Started

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env   # fill in your keys
uvicorn app.main:app --reload
```

### Mobile

```bash
cd mobile
npm install
npx expo start
```

## Disclaimer

Circana is a wellness and educational tool, not a medical device or diagnostic service. All lab interpretations and menopause predictions are for informational purposes only and should be discussed with a qualified healthcare provider. This project is a portfolio/learning project and is not intended for clinical use.
