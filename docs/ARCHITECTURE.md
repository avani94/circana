# Circana — System Architecture

## Layers

| Layer | Components | Key detail |
|---|---|---|
| 1. Mobile App | React Native (Expo) | Chat UI, voice recorder, camera, cycle calendar, insights dashboard |
| 2. API Gateway | FastAPI + JWT Auth | 20+ REST endpoints, SSE streaming for AI, rate limiting, CORS |
| 3. AI Agent | LangGraph 5-node graph | Context load → Intent classify → Tool call → Reason → Stream |
| 4. Voice Pipeline | Whisper → Claude NLP | Audio → transcript → structured symptom JSON → Supabase log |
| 5. Vision Pipeline | Claude Vision API | Lab PDF/photo → extracted biomarkers → trend analysis |
| 6. ML Engine | LSTM + XGBoost | Cycle prediction + menopause staging, daily background jobs |
| 7. Data Layer | Supabase Postgres | 8 tables, RLS on all, encrypted at rest, auto-delete media files |

```
┌─────────────────┐      ┌──────────────────┐      ┌───────────────────┐
│  Mobile (Expo)   │◄────►│  FastAPI Gateway  │◄────►│  Supabase Postgres │
│  Chat / Voice /  │ SSE  │  JWT / REST / SSE │      │  RLS + Auth        │
│  Camera / Cal.   │      └────────┬─────────┘      └───────────────────┘
└─────────────────┘               │
                                   ▼
                         ┌───────────────────┐
                         │  LangGraph Agent   │
                         │  Context→Intent→   │
                         │  Tool→Reason→Stream │
                         └────────┬──────────┘
                    ┌─────────────┼─────────────┐
                    ▼             ▼             ▼
             ┌───────────┐ ┌────────────┐ ┌────────────┐
             │  Whisper  │ │Claude Vision│ │ LSTM/XGBoost│
             │  (voice)  │ │ (labs/photo)│ │  (predict)  │
             └───────────┘ └────────────┘ └────────────┘
```

## Database Schema (Supabase / Postgres)

See [`backend/app/db/schema.sql`](../backend/app/db/schema.sql) for the full DDL. Tables:

- `users` — id, email, avg_cycle_length, timezone
- `cycles` — id, user_id, start_date, end_date, phase, cycle_length
- `logs` — id, user_id, logged_at, log_type, content (jsonb), source, cycle_day, phase
- `lab_results` — id, user_id, test_date, source, raw_text, biomarkers (jsonb), cycle_day
- `biomarker_history` — id, user_id, lab_result_id, biomarker_name, value, unit, flag, cycle_day
- `conversations` — id, user_id, messages (jsonb[]), context_snapshot (jsonb)
- `predictions` — id, user_id, prediction_type, predicted_date, confidence, was_accurate
- `menopause_assessments` — id, user_id, stage, estimated_year_low, estimated_year_high, stage_confidence, key_signals
- `insights` — id, user_id, insight_type, title, body, data_points (jsonb), dismissed

## API Endpoints (FastAPI)

| Group | Method | Endpoint | Description |
|---|---|---|---|
| Auth | POST | /auth/signup | Create account |
| Auth | POST | /auth/login | Get JWT token |
| Auth | GET | /auth/me | Current user profile |
| Cycles | POST | /cycles/start | Log period start |
| Cycles | POST | /cycles/end | Log period end |
| Cycles | GET | /cycles/current | Active cycle + phase |
| Cycles | GET | /cycles/history | Past cycles list |
| Logging | POST | /logs/text | Manual text log |
| Logging | POST | /logs/voice | Audio → Whisper → structured log |
| Logging | POST | /logs/photo | Image → Claude Vision → log |
| Logging | GET | /logs/today | Today's entries |
| Logging | GET | /logs/range | Date range query |
| AI Chat | POST | /chat | Stream AI response via SSE |
| AI Chat | GET | /chat/history | Past conversations |
| Lab Results | POST | /labs/upload | Upload PDF or image |
| Lab Results | POST | /labs/manual | Enter values manually |
| Lab Results | GET | /labs/history | All past lab results |
| Lab Results | GET | /labs/biomarker/{name} | Trend for one biomarker |
| Menopause | GET | /menopause/assessment | Current stage + prediction |
| Menopause | GET | /menopause/timeline | Historical assessments |
| Menopause | POST | /menopause/symptoms | Log menopause symptom |
| Menopause | GET | /menopause/insights | Personalised guidance |
| Insights | GET | /insights | Pattern cards for dashboard |
| Insights | GET | /predictions/upcoming | Next period, energy dips |
| Insights | POST | /predictions/feedback | Was prediction accurate? |

## LangGraph Agent Design

1. **Context Loader** — Fetches current cycle phase + day, last 7 days of logs, latest lab panel, biomarker trends, current menopause stage, known patterns.
2. **Intent Classifier** — Determines intent: `log_request | health_question | symptom_report | general_chat`. Routes to the correct downstream node.
3. **Tool Caller** (conditional) — If log intent: writes to Supabase. If lab upload: triggers extraction pipeline. If question: passes context to reasoning node.
4. **Reasoning Engine** — Claude API call with full user context. Prompt enforces: cite cycle phase, reference lab values, name the pattern, avoid generic advice, stay under 150 words.
5. **Response Streamer** — Streams Claude's response back via SSE. Stores conversation with context snapshot in DB. Logs to LangSmith for eval.

## Key Biomarkers Tracked

| Biomarker | Normal Range | Significance | Flag category |
|---|---|---|---|
| FSH | Day 3: 3-10 mIU/mL | Rising trend = key perimenopause signal | Menopause |
| AMH | 1.0-3.0 ng/mL | Best single ovarian reserve + menopause predictor | Menopause |
| Estradiol (E2) | Day 3: 25-75 pg/mL | Primary estrogen, chronically low = perimenopause | Menopause |
| LH | 2-15 mIU/mL | LH surge triggers ovulation | Cycle |
| Progesterone | Luteal: 5-20 ng/mL | Confirms ovulation occurred | Cycle |
| Ferritin | 12-150 ng/mL | Low = hidden cause of fatigue, brain fog | Energy |
| TSH | 0.4-4.0 mIU/L | Hypothyroidism causes irregular cycles + fatigue | Energy |
| Vitamin D | 30-80 ng/mL | Low linked to worse PMS, mood disruption | Mood |
| Testosterone | 15-70 ng/dL | High = possible PCOS, low = reduced libido peri/post-menopause | Menopause |
| HbA1c | < 5.7% | Insulin resistance affects PCOS and cycle regularity | Metabolic |
