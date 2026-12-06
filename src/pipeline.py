# ETL-Pipeline (Extract -> aus 2 REST-APIs, Transform -> Daten zusammenführen, erkennen & berechnen und
# Load -> in DB speichern
import sqlite3
from pathlib import Path
import pandas as pd
import requests

API_BASE_URL = "http://127.0.0.1:8000"
DB_PATH = Path("data/hr_sync.db")

def fetch_api_data(base_url: str = API_BASE_URL) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Ruft Zeiterfassungs- und Urlaubsdaten von den beiden API-Endpunkten ab."""
    # API-URL wird ausgerufen mit maximal 5 Sekunden Wartezeit
    time_resp = requests.get(f"{base_url}/api/timetracking", timeout=5)
    vac_resp = requests.get(f"{base_url}/api/vacations", timeout=5)

    # Bewusste Python Fehlermeldung statt leere Daten weiterzumachen oder nur Server Fehlercode zu triggern
    time_resp.raise_for_status()
    vac_resp.raise_for_status()

    # Übersetzung der JSON Datei in Dictionary
    time_json = time_resp.json()
    vac_json = vac_resp.json()

    # Mitarbeiter-Stammdaten (JSON Keys von Strings zurück in Integers umwandeln)
    employees = {int(k): v for k, v in time_json["employees"].items()}

    return employees, pd.DataFrame(time_json["data"]), pd.DataFrame(vac_json["data"])

def detect_conflicts(df_time: pd.DataFrame, df_vac: pd.DataFrame, employees: dict) -> pd.DataFrame:
    """Findet Tage, an denen ein Mitarbeiter Projektzeit gebucht hat, obwohl Urlaub genehmigt war."""
    # Nur genehmigte Anträge werden beachtet, offene ignoriert
    approved_vac = df_vac[df_vac["status"] == "approved"]

    # Inner Join auf user_id und date findet exakte Überschneidungen
    conflicts = pd.merge(df_time, approved_vac, on=["user_id", "date"], how="inner")

    if conflicts.empty:
        return pd.DataFrame(columns=["user_id", "name", "date", "project", "hours", "conflict_reason"])

    # mit map wird jede ID überprüft und schaut im employees dict nach dem Klarnamen für die ID
    conflicts["name"] = conflicts["user_id"].map(lambda uid: employees[uid]["name"])
    conflicts["conflict_reason"] = "Arbeitszeit während genehmigtem Urlaub gebucht"

    return conflicts[["user_id", "name", "date", "project", "hours", "conflict_reason"]]

def calculate_employee_summary(employees: dict, df_time: pd.DataFrame, df_vac: pd.DataFrame) -> pd.DataFrame:
    """Berechnet Soll/Ist-Stunden, Überstunden und Resturlaub pro Mitarbeiter."""
    summary_rows = []

    for user_id, info in employees.items():
        daily_hours = info["weekly_target_hours"] / 5.0

        # Geleistete Projektstunden
        user_time = df_time[df_time["user_id"] == user_id]
        worked_hours = float(user_time["hours"].sum()) if not user_time.empty else 0.0

        # Genehmigte Urlaubstage
        user_vac_approved = df_vac[(df_vac["user_id"] == user_id) & (df_vac["status"] == "approved")]
        approved_days = float(user_vac_approved["days"].sum()) if not user_vac_approved.empty else 0.0

        # Offene Urlaubsanträge (pending)
        user_vac_pending = df_vac[(df_vac["user_id"] == user_id) & (df_vac["status"] == "pending")]
        pending_days = float(user_vac_pending["days"].sum()) if not user_vac_pending.empty else 0.0

        # Effektive Soll-Stunden in dieser Woche (Wochen-Soll minus Urlaubsgutschrift)
        vacation_credit_hours = approved_days * daily_hours
        effective_target_hours = info["weekly_target_hours"] - vacation_credit_hours
        overtime_hours = round(worked_hours - effective_target_hours, 2)

        # Resturlaub
        remaining_vacation = round(info["annual_vacation_days"] - approved_days, 1)

        summary_rows.append({
            "user_id": user_id,
            "name": info["name"],
            "role": info["role"],
            "weekly_target_hours": info["weekly_target_hours"],
            "vacation_credit_hours": vacation_credit_hours,
            "effective_target_hours": effective_target_hours,
            "worked_hours": worked_hours,
            "overtime_hours": overtime_hours,
            "approved_vacation_days": approved_days,
            "pending_vacation_days": pending_days,
            "remaining_vacation_days": remaining_vacation
        })

    return pd.DataFrame(summary_rows)

def save_to_sqlite(df_summary: pd.DataFrame, df_conflicts: pd.DataFrame, df_time: pd.DataFrame,
                   db_path: Path = DB_PATH) -> None:
    """Speichert die verarbeiteten Tabellen in einer SQLite-Datenbank."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        df_summary.to_sql("employee_summary", conn, if_exists="replace", index=False)
        df_conflicts.to_sql("conflicts", conn, if_exists="replace", index=False)
        df_time.to_sql("time_entries", conn, if_exists="replace", index=False)

def run_pipeline() -> None:
    """Führt den kompletten ETL-Prozess aus."""
    print("1. Rufe Daten von den APIs ab...")
    employees, df_time, df_vac = fetch_api_data()

    print("2. Prüfe auf Urlaubskonflikte & berechne Kennzahlen...")
    df_conflicts = detect_conflicts(df_time, df_vac, employees)
    df_summary = calculate_employee_summary(employees, df_time, df_vac)

    print("3. Speichere Ergebnisse in SQLite-Datenbank...")
    save_to_sqlite(df_summary, df_conflicts, df_time)

    print("\n--- ERGEBNIS: MITARBEITER-ÜBERSICHT ---")
    print(df_summary[["name", "effective_target_hours", "worked_hours", "overtime_hours",
                      "remaining_vacation_days"]].to_string(index=False))

    print("\n--- ERGEBNIS: ERKANNTE KONFLIKTE ---")
    print(df_conflicts.to_string(index=False))

if __name__ == "__main__":
    run_pipeline()
