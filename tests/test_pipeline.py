import pandas as pd
from src.pipeline import calculate_employee_summary, detect_conflicts

def test_detect_conflicts_approved():
    """Prüft, ob Arbeit während genehmigtem Urlaub als Konflikt erkannt wird."""
    employees = {1: {"name": "Anna Schmidt", "role": "Dev", "weekly_target_hours": 40.0, "annual_vacation_days": 30}}

    df_time = pd.DataFrame([
        {"user_id": 1, "date": "2026-05-04", "project": "Alpha", "hours": 8.0},  # Konflikt!
        {"user_id": 1, "date": "2026-05-05", "project": "Alpha", "hours": 8.0},  # Normaler Arbeitstag
    ])

    df_vac = pd.DataFrame([
        {"user_id": 1, "date": "2026-05-04", "days": 1.0, "status": "approved"},
        {"user_id": 1, "date": "2026-05-06", "days": 1.0, "status": "pending"},   # Nur beantragt, kein Konflikt
    ])

    conflicts = detect_conflicts(df_time, df_vac, employees)

    assert len(conflicts) == 1
    assert conflicts.iloc[0]["date"] == "2026-05-04"
    assert conflicts.iloc[0]["name"] == "Anna Schmidt"

def test_detect_conflicts_pending():
    """Prüft, dass offene (pending) Urlaubsanträge keinen Konflikt auslösen."""
    employees = {1: {"name": "Anna Schmidt", "role": "Dev", "weekly_target_hours": 40.0, "annual_vacation_days": 30}}
    df_time = pd.DataFrame([{"user_id": 1, "date": "2026-05-06", "project": "Alpha", "hours": 8.0}])
    df_vac = pd.DataFrame([{"user_id": 1, "date": "2026-05-06", "days": 1.0, "status": "pending"}])

    conflicts = detect_conflicts(df_time, df_vac, employees)

    assert conflicts.empty

def test_calculate_employee_summary_reduces_target_hours_for_vacation():
    """Prüft, ob ein genehmigter Urlaubstag korrekt vom Wochen-Soll abgezogen wird."""
    employees = {1: {"name": "Max Mustermann", "role": "QA", "weekly_target_hours": 40.0, "annual_vacation_days": 30}}

    # 32 Stunden gearbeitet (4 Tage à 8h)
    df_time = pd.DataFrame([{"user_id": 1, "date": "2026-05-04", "project": "Beta", "hours": 32.0}])
    # 1 Tag genehmigter Urlaub (= 8h Gutschrift)
    df_vac = pd.DataFrame([{"user_id": 1, "date": "2026-05-08", "days": 1.0, "status": "approved"}])

    summary = calculate_employee_summary(employees, df_time, df_vac)
    row = summary.iloc[0]

    assert row["vacation_credit_hours"] == 8.0
    assert row["effective_target_hours"] == 32.0
    assert row["overtime_hours"] == 0.0
    assert row["remaining_vacation_days"] == 29.0


def test_calculate_employee_summary_overtime_and_part_time():
    """Prüft Überstundenberechnung bei einer Teilzeitkraft (20h/Woche = 4h/Tag)."""
    employees = {2: {"name": "Lisa Weber", "role": "Data", "weekly_target_hours": 20.0, "annual_vacation_days": 25}}

    # 18 Stunden gearbeitet
    df_time = pd.DataFrame([{"user_id": 2, "date": "2026-05-04", "project": "Gamma", "hours": 18.0}])
    # 1 Tag Urlaub (= 4h Gutschrift -> effektives Soll = 16h -> +2h Überstunden)
    df_vac = pd.DataFrame([{"user_id": 2, "date": "2026-05-05", "days": 1.0, "status": "approved"}])

    summary = calculate_employee_summary(employees, df_time, df_vac)
    row = summary.iloc[0]

    assert row["effective_target_hours"] == 16.0
    assert row["overtime_hours"] == 2.0
