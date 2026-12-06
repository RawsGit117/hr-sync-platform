import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

# Seiten-Konfiguration (Tab)
st.set_page_config(page_title="HR Platform", layout="wide")

# DB Pfad um auf Daten zuzugreifen
DB_PATH = Path("data/hr_sync.db")

@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Lädt die drei Tabellen aus der SQLite-Datenbank."""
    with sqlite3.connect(DB_PATH) as conn:
        df_summary = pd.read_sql("SELECT * FROM employee_summary", conn)
        df_conflicts = pd.read_sql("SELECT * FROM conflicts", conn)
        df_time = pd.read_sql("SELECT * FROM time_entries", conn)
    return df_summary, df_conflicts, df_time

def main():
    st.title("Zeit & Urlaub Dashboard")
    st.markdown("Automatisierter Abgleich von **Projekt-Zeiterfassung** und **Urlaubsverwaltung**.")

    # Prüfen, ob die Pipeline schon gelaufen ist
    if not DB_PATH.exists():
        st.error("⚠️ Datenbank nicht gefunden! Bitte führe zuerst `python src/pipeline.py` aus.")
        st.stop()

    df_summary, df_conflicts, df_time = load_data()

    # --- SIDEBAR (Filter für Manager) ---
    st.sidebar.header("Filter")
    employee_options = ["Alle Mitarbeiter"] + df_summary["name"].tolist()
    selected_employee = st.sidebar.selectbox("Mitarbeiter auswählen:", employee_options)

    if selected_employee != "Alle Mitarbeiter":
        user_id = df_summary.loc[df_summary["name"] == selected_employee, "user_id"].values[0]
        df_summary_filtered = df_summary[df_summary["user_id"] == user_id]
        df_conflicts_filtered = df_conflicts[df_conflicts["user_id"] == user_id]
        df_time_filtered = df_time[df_time["user_id"] == user_id]
    else:
        df_summary_filtered = df_summary
        df_conflicts_filtered = df_conflicts
        df_time_filtered = df_time

    # --- 1. TOP KPI-KACHELN ---
    st.subheader("Wichtigste Kennzahlen (KPIs)")
    col1, col2, col3, col4 = st.columns(4)

    total_target = df_summary_filtered["effective_target_hours"].sum()
    total_worked = df_summary_filtered["worked_hours"].sum()
    total_overtime = df_summary_filtered["overtime_hours"].sum()
    conflict_count = len(df_conflicts_filtered)

    col1.metric("Effektive Soll-Stunden", f"{total_target:.1f} h")
    col2.metric("Geleistete Stunden", f"{total_worked:.1f} h")
    col3.metric("Überstunden-Saldo", f"{total_overtime:+.1f} h")
    col4.metric("Urlaubskonflikte", f"{conflict_count}", delta="Kritisch" if conflict_count > 0 else "OK", delta_color="inverse")

    st.divider()

    # --- 2. KONFLIKT-WARNUNGEN ---
    st.subheader("Erkannte Urlaubskonflikte")
    if df_conflicts_filtered.empty:
        st.success("Keine Konflikte gefunden!")
    else:
        st.warning(f"Achtung: Es wurden {len(df_conflicts_filtered)} Buchung(en) während genehmigtem Urlaub erkannt!")
        st.dataframe(df_conflicts_filtered, use_container_width=True, hide_index=True)

    st.divider()

    # --- 3. DIAGRAMME & MITARBEITER-ÜBERSICHT ---
    st.subheader("Stundenverteilung nach Projekt")
    if not df_time_filtered.empty:
        project_hours = df_time_filtered.groupby("project")["hours"].sum()
        st.bar_chart(project_hours)
    else:
        st.info("Keine Projektbuchungen für diese Auswahl vorhanden.")

    st.subheader("Detaillierte Mitarbeiter-Übersicht")
    st.dataframe(df_summary_filtered, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
