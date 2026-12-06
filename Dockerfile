# Schlankes offizielles Python-Image als Basis
FROM python:3.11-slim

# Arbeitsverzeichnis im Container setzen
WORKDIR /app

# Abhängigkeiten kopieren und installieren (nutzt Docker-Cache optimal)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Restlichen Projektcode kopieren
COPY . .

# Streamlit-Port freigeben
EXPOSE 8501

# Dashboard starten (0.0.0.0 macht es außerhalb des Containers erreichbar)
CMD ["streamlit", "run", "src/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
