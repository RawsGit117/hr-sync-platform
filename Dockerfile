# Schlankes offizielles Python-Image als Basis
FROM python:3.11-slim

# Arbeitsverzeichnis im Container setzen
WORKDIR /app

# Abhängigkeiten kopieren und installieren (nutzt Docker-Cache optimal)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Restlichen Projektcode kopieren
COPY . .

# Start-Skript ausführbar machen (inkl. Fix für Windows-Zeilenumbrüche -> "sed")
RUN sed -i 's/\r$//' entrypoint.sh && chmod +x entrypoint.sh

# Streamlit-Port freigeben
EXPOSE 8501

# Entrypoint starten
CMD ["./entrypoint.sh"]
