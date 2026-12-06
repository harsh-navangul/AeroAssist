# AEROASSIST
Hackathon prototype: multilingual voice copilot for pilots (fictional Meridian Airways, A320neo). Demo data only.

Setup (Cloud Shell):
    cd ~/aeroassist && source venv/bin/activate
Smoke test:
    python scripts/smoke_test.py
Run:
    uvicorn app.main:app --host 0.0.0.0 --port 8080
Auth uses Application Default Credentials. No API key.
