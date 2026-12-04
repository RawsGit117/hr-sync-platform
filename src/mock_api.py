from fastapi import FastAPI

app = FastAPI(
    title="HR-Sync-Platform Mock API",
    description="Simuliert Tool A (Zeiterfassung) und Tool B (Urlaubsverwaltung)",
    version="1.0.0"
)

# Stammdaten der Mitarbeiter (Soll-Stunden pro Woche & Jahresurlaub)
EMPLOYEES = {
    1: {"name": "Max Mustermann", "role": "Software Engineer", "weekly_target_hours": 40.0,
        "annual_vacation_days": 30.0},
    2: {"name": "Erika Musterfrau", "role": "Data Analyst", "weekly_target_hours": 35.0, "annual_vacation_days": 28.0},
    3: {"name": "Lukas Weber", "role": "Project Manager", "weekly_target_hours": 40.0, "annual_vacation_days": 30.0},
}

# Tool A: Zeiterfassung (Projektbuchungen)
FAKE_TIMETRACKING_DB = [
    # Max Mustermann (Soll: 8h/Tag -> 40h/Woche)
    {"user_id": 1, "date": "2026-11-02", "project": "Cloud Migration", "hours": 8.5},
    {"user_id": 1, "date": "2026-11-03", "project": "Cloud Migration", "hours": 8.0},
    {"user_id": 1, "date": "2026-11-04", "project": "Internal Tools", "hours": 9.0},
    # Konflikt: Max bucht am 05.11. Projektzeit, obwohl er genehmigten Urlaub hat!
    {"user_id": 1, "date": "2026-11-05", "project": "Cloud Migration", "hours": 4.0},

    # Erika Musterfrau (Soll: 7h/Tag -> 35h/Woche)
    {"user_id": 2, "date": "2026-11-02", "project": "AI Analytics", "hours": 7.0},
    {"user_id": 2, "date": "2026-11-03", "project": "AI Analytics", "hours": 7.5},
    {"user_id": 2, "date": "2026-11-04", "project": "AI Analytics", "hours": 7.0},
    {"user_id": 2, "date": "2026-11-05", "project": "AI Analytics", "hours": 6.5},

    # Lukas Weber (Soll: 8h/Tag -> 40h/Woche)
    {"user_id": 3, "date": "2026-11-02", "project": "Customer Portal", "hours": 8.0},
    {"user_id": 3, "date": "2026-11-03", "project": "Customer Portal", "hours": 8.0},
]

# Tool B: Urlaubsverwaltung
FAKE_VACATIONS_DB = [
    {"user_id": 1, "date": "2026-11-05", "status": "approved", "days": 1.0},
    {"user_id": 1, "date": "2026-11-06", "status": "approved", "days": 1.0},
    {"user_id": 1, "date": "2026-12-24", "status": "pending", "days": 1.0},
    {"user_id": 2, "date": "2026-11-06", "status": "approved", "days": 1.0},
    {"user_id": 3, "date": "2026-11-04", "status": "approved", "days": 1.0},
    {"user_id": 3, "date": "2026-11-05", "status": "approved", "days": 1.0},
    {"user_id": 3, "date": "2026-11-06", "status": "approved", "days": 1.0},
]

# "Endpunkt": Wenn jemand diese URL aufruft, werden die Funktionen ausgeführt.
@app.get("/")
def read_root():
    return {
        "message": "HR-Sync-Platform API läuft!",
        "docs": "http://127.0.0",
        "endpoints": ["/api/timetracking", "/api/vacations"]
    }

@app.get("/api/timetracking")
def get_timetracking():
    """Liefert alle Projektzeiten sowie die Soll-Stunden der Mitarbeiter."""
    return {
        "status": "success",
        "employees": EMPLOYEES,
        "data": FAKE_TIMETRACKING_DB
    }

@app.get("/api/vacations")
def get_vacations():
    """Liefert alle Urlaubsanträge sowie den Jahresurlaubsanspruch."""
    return {
        "status": "success",
        "employees": EMPLOYEES,
        "data": FAKE_VACATIONS_DB
    }
