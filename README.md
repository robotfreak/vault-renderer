# vault-renderer

Obsidian Vault Web-Interface — Rendert Markdown-Vaults als durchsuchbare Web-Oberfläche.

## ✨ Features

- 🌙 **Dark Mode** mit Toggle
- 📁 **Ordner-Ansicht** für Vault-Strukturen
- 🔗 **Obsidian-Links** [[Link|Text]] werden automatisch konvertiert
- 📊 **Tabellen** mit korrektem Styling
- 🚀 **Flask-basiert** (leichtgewichtig, schnell)
- ⚙️ **Systemd-Service** für Production

## 🚀 Quick Start

```bash
# Installation
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env      # VAULT_PATH eintragen

# Starten
venv/bin/python app.py

# Auf Port 8054 öffnen
http://localhost:8054
```

## 📁 Struktur

```
vault-renderer/
├── app.py                 # Flask-Anwendung
├── .env.example           # Vorlage für die Einstellungen
├── requirements.txt       # Python-Abhängigkeiten
├── templates/             # HTML-Templates
│   ├── base.html         # Layout mit Navigation
│   ├── index.html        # Startseite
│   ├── page.html         # Markdown-Seite
│   └── folder.html       # Ordner-Ansicht
├── static/               # Statische Dateien (CSS, JS)
└── vault-renderer.service # Systemd-Service-Datei
```

## ⚙️ Konfiguration

Alle Einstellungen stehen in `.env` neben `app.py` (nicht in Git, Vorlage `.env.example`). `app.py` muss
nicht geändert werden.

| Variable | Bedeutung | Standard |
|---|---|---|
| `VAULT_PATH` | Ordner, der angezeigt wird. Relative Pfade gelten ab dem Ordner von `app.py` | keiner, Pflicht |
| `VAULT_TITLE` | Überschrift und Seitentitel | Name des Ordners |
| `PORT` | Port | `8054` |
| `HOST` | Adresse, auf der der Dienst lauscht | `0.0.0.0` (ganzes Netz) |

Das Menü zeigt die Ordner der obersten Ebene von `VAULT_PATH`, in denen Markdown-Dateien liegen. Gibt es dort eine `00-Uebersicht.md`, ist sie die
Startseite.

## 🔧 Systemd-Service installieren

`vault-renderer.service` ist eine Vorlage. Der erste Befehl setzt den eigenen Benutzer und den aktuellen Ordner ein:

```bash
sed "s|@USER@|$USER|; s|@DIR@|$PWD|" vault-renderer.service | sudo tee /etc/systemd/system/vault-renderer.service
sudo systemctl daemon-reload
sudo systemctl enable vault-renderer
sudo systemctl start vault-renderer
```

## 📊 Verwendung als Submodule

```bash
# In einem Projekt hinzufügen
git submodule add git@github.com:robotfreak/vault-renderer.git

cd vault-renderer
cp .env.example .env
# In .env VAULT_PATH auf den Vault des Projekts zeigen lassen und PORT wählen (z. B. 8053, 8054)
```

## 🎯 Projekte die vault-renderer verwenden

- **Repair-Café** — Port 8054
- **Makerspace-Verwaltung** — Port 8053

## 📝 Lizenz

MIT License

---

**vault-renderer** — Made with ❤️ for berlinCreators Makerspace & Repair-Café
