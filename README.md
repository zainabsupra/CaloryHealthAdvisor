# CaloryHealthAdvisor Backend

## Setup
1. Create and activate `.venv`
2. Copy `.env.example` to `.env` and fill in your keys (`ALLOW_DEV_NO_AUTH=false`)
3. Run unit tests: `python -m unittest discover -s tests -p "test_*.py" -v`
## Milestone 1 (Week 10) Summary

### Database & RLS
- Verified `public` schema tables in Supabase: `exercises`, `food_cache`, `meal_items`, `meals`, `profiles`, `user_goals`, `workout_sessions`.
- Row-Level Security (RLS) enabled on user-owned tables (`meal_items`, `workout_sessions`, etc.) with catalog read policies on `exercises`.

### Local Setup & Environment
- Create `.env` from `.env.example` (never commit `.env`).
- Required env vars (values omitted): Supabase project URL/keys, OpenAI API key, and any food/LLM keys used by `services/`.
- Activate `.venv` and install dependencies before running the Flask app locally:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
