# 4-Week Build Roadmap

## Week 1 — Foundation: Backend + Data Layer
- Day 1-2: Supabase setup — all 9 tables, RLS policies, Auth configured
- Day 3-4: FastAPI scaffold — project structure, JWT auth middleware, all endpoints stubbed
- Day 5-6: Cycle phase detection logic — given start date + cycle length, compute phase and day
- Day 7: React Native (Expo) scaffold — auth screens, basic log screen, API client connected

**Deliverable:** working API — sign up, log a period, log symptoms, query current phase.

## Week 2 — AI Brain: LangGraph + Voice + Vision
- Day 8-9: LangGraph 5-node agent — context loader, intent classifier, reasoning engine
- Day 10-11: `/chat` endpoint with SSE streaming + React Native chat UI (streamed tokens)
- Day 12: Whisper voice logging — record audio, POST to `/logs/voice`, extract symptoms with Claude
- Day 13-14: Photo logging — Claude Vision API for meal/skin/lab photos, structured JSON output

**Deliverable:** ask "why am I tired?" and get a cycle-aware answer. Voice logging works.

## Week 3 — Lab Results + Menopause + Predictions
- Day 15-16: Lab ingestion pipeline — PDF parser + Claude Vision extraction + biomarker normalisation
- Day 17: Biomarker trend tracking — longitudinal queries, flag rising FSH / declining AMH
- Day 18-19: Menopause stage classifier (XGBoost, 12 features) + `/menopause` endpoints
- Day 20-21: LSTM cycle prediction + pattern detection background jobs + insights dashboard

**Deliverable:** upload a lab report, see biomarker trends, get menopause stage estimate.

## Week 4 — Polish + Eval + Deploy + Ship
- Day 22-23: Evaluation harness — 50 test Q&As, LangSmith integration, measure answer quality
- Day 24-25: Deploy FastAPI to Railway — SSL, CORS, environment variables, verify all endpoints
- Day 26: Expo Go build — shareable demo link, push notifications for predictions
- Day 27-28: README with architecture diagram + demo video (Loom) + LinkedIn post drafted

**Deliverable:** live app with shareable URL, documented metrics, resume bullets written.
