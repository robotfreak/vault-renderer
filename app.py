#!/usr/bin/env python3
"""
Vault Renderer
Rendert einen Obsidian Vault (oder einen Ordner daraus) als Web-Interface.
Einstellungen kommen aus .env neben app.py, siehe .env.example.
"""

from flask import Flask, render_template, send_from_directory, abort, url_for
import os
import sys
import markdown
import re
from pathlib import Path
from dotenv import load_dotenv


def convert_obsidian_links(text, base_path=''):
    """Konvertiert [[Obsidian Link|Text]] und relative [Markdown](url) Links"""
    
    # 1. Obsidian Bilder-Links ![[Bild.png]] konvertieren → <img src="...">
    # WICHTIG: MUSS vor [[Link]] kommen, sonst wird ![[...]] zu !<a href="...">
    def replace_obsidian_image(match):
        image_path = match.group(1)
        
        # Nur Bilder mit Extension behandeln
        image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp')
        if not image_path.lower().endswith(image_extensions):
            return match.group(0)  # Kein Bild → unverändert lassen
        
        # Relative Pfade mit ../ auflösen
        if image_path.startswith('../'):
            # ../99-Assets/... → /vault/99-Assets/...
            clean_path = '/vault/' + os.path.normpath(f'/vault/{base_path}{image_path}').lstrip('/vault/').lstrip('/')
            return f'<img src="{clean_path}" alt="{os.path.basename(image_path)}">'
        else:
            # Einfacher Pfad: Ordner/Bild.png
            folder = ''
            file_name = image_path
            if '/' in image_path:
                parts = image_path.rsplit('/', 1)
                folder = parts[0] + '/'
                file_name = parts[1]
            
            if folder:
                img_url = f'/vault/{base_path}{folder}{file_name}'
            else:
                img_url = f'/vault/{base_path}{file_name}'
            return f'<img src="{img_url}" alt="{file_name}">'
    
    text = re.sub(r'!\[\[([^\]]+)\]\]', replace_obsidian_image, text)
    
    # 2. [[Obsidian Link|Text]] konvertieren
    def replace_obsidian(match):
        link_text = match.group(1)
        display_text = link_text
        if '|' in link_text:
            link_text, display_text = link_text.split('|', 1)
        
        folder = ''
        file_name = link_text
        
        if '/' in link_text:
            parts = link_text.rsplit('/', 1)
            folder = parts[0] + '/'
            file_name = parts[1]
        
        # Entscheidung: Ordner oder Datei?
        # 1. Wenn mit / endet → immer Ordner
        # 2. Wenn / im Pfad → Datei (z.B. Ordner/Datei)
        # 3. Wenn kein / und kein . im Namen → Ordner
        # 4. Sonst → Datei
        if link_text.endswith('/'):
            link_url = f'/vault/{base_path}{folder}{file_name}'  # Ordner, kein .md
        elif '/' in link_text:
            # Pfad mit Datei → .md hinzufügen
            if not file_name.endswith('.md'):
                file_name += '.md'
            link_url = f'/vault/{base_path}{folder}{file_name}'
        elif '.' not in file_name:
            # Kein Punkt im Namen → wahrscheinlich Ordner
            link_url = f'/vault/{base_path}{file_name}'  # Kein .md
        else:
            # Hat einen Punkt → Datei
            if not file_name.endswith('.md'):
                file_name += '.md'
            link_url = f'/vault/{base_path}{file_name}'
        
        return f'<a href="{link_url}">{display_text}</a>'
    
    text = re.sub(r'\[\[([^\]]+)\]\]', replace_obsidian, text)
    
    # 3. Markdown Bilder-Links ![Alt](url) konvertieren → <img src="...">
    def replace_image(match):
        alt = match.group(1)
        url = match.group(2)
        
        # Externe Links und absolute Pfade nicht verändern
        if url.startswith('http') or url.startswith('/'):
            return match.group(0)
        
        # Bilder mit Extension (.png, .jpg, .gif, .svg, etc.) → Pfad korrigieren
        image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp')
        if url.lower().endswith(image_extensions):
            if url.startswith('../'):
                # Relativer Pfad mit .. → Pfad bereinigen
                clean_path = '/vault/' + os.path.normpath(f'/vault/{url}').lstrip('/vault/').lstrip('/')
                return f'<img src="{clean_path}" alt="{alt}">'
            else:
                # Einfacher relativer Pfad
                return f'<img src="/vault/{base_path}{url}" alt="{alt}">'
        
        return match.group(0)  # Kein Bild → unverändert lassen
    
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_image, text)
    
    # 4. Relative [Markdown](url) Links konvertieren (KEINE Bilder!)
    def replace_md_link(match):
        display = match.group(1)
        url = match.group(2)
        
        # Externe Links und absolute Pfade nicht verändern
        if url.startswith('http') or url.startswith('/'):
            return match.group(0)
        
        # PDF-Links und Bilder (und andere Dateien) nicht verändern - KEIN .md anhängen!
        if '.' in url and not url.endswith('.md'):
            # Hat eine Extension (.pdf, .png, .jpg, .gif, etc.) → nicht verändern
            if url.startswith('../'):
                # Relativer Pfad mit .. → Pfad bereinigen (../ auflösen)
                # Aus ../99-Assets/Bild.png wird /vault/99-Assets/Bild.png
                clean_path = f'/vault/{url}'
                clean_path = '/vault/' + os.path.normpath(clean_path).lstrip('/vault/').lstrip('/')
                return f'<a href="{clean_path}">{display}</a>'
            else:
                # Einfacher relativer Pfad (z.B. Ordner/Bild.png)
                # base_path davor setzen
                return f'<a href="/vault/{base_path}{url}">{display}</a>'
        
        # Markdown-Links (.md oder keine Extension → als Markdown behandeln)
        folder = base_path if base_path else ''
        if url.endswith('/'):
            # Ordner → kein .md
            link_url = f'/vault/{folder}{url.rstrip("/")}'
        else:
            # Datei → .md anhängen wenn nicht schon vorhanden
            if not url.endswith('.md'):
                url += '.md'
            link_url = f'/vault/{folder}{url}'
        
        return f'<a href="{link_url}">{display}</a>'
    
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_md_link, text)
    return text


app = Flask(__name__)

# Konfiguration: .env neben app.py oder Umgebungsvariablen
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))


def vault_path_from_env():
    """Absoluter Pfad zum Vault; relative Angaben gelten ab dem Programmordner"""
    value = os.getenv('VAULT_PATH')
    if not value:
        sys.exit('VAULT_PATH fehlt. In .env neben app.py eintragen, siehe .env.example')
    path = os.path.normpath(os.path.join(BASE_DIR, os.path.expanduser(value)))
    if not os.path.isdir(path):
        sys.exit(f'VAULT_PATH ist kein Ordner: {path}')
    return path


VAULT_PATH = vault_path_from_env()
VAULT_TITLE = os.getenv('VAULT_TITLE') or os.path.basename(VAULT_PATH)
HOST = os.getenv('HOST') or '0.0.0.0'
PORT = int(os.getenv('PORT') or 8054)


@app.context_processor
def navigation():
    """Titel und Menü für alle Seiten: Ordner der obersten Ebene mit Markdown-Dateien, ohne Nummer davor"""
    folders = sorted(d.name for d in Path(VAULT_PATH).iterdir()
                     if d.is_dir() and not d.name.startswith('.') and any(d.rglob('*.md')))
    return {
        'vault_title': VAULT_TITLE,
        'vault_folders': [(name, re.sub(r'^\d+-', '', name)) for name in folders],
    }


@app.route('/')
def index():
    """Startseite mit Vault-Übersicht"""
    uebersicht_path = os.path.join(VAULT_PATH, '00-Uebersicht.md')
    if os.path.exists(uebersicht_path):
        with open(uebersicht_path, 'r') as f:
            content = f.read()
        # ERST Links konvertieren, DANN Markdown rendern!
        content = convert_obsidian_links(content)
        html = markdown.markdown(content, extensions=['tables', 'fenced_code'])
        return render_template('page.html', title=VAULT_TITLE, content=html)
    else:
        return render_template('index.html')


@app.route('/vault/<path:filename>')
def vault_file(filename):
    """Vault Markdown-Dateien rendern oder Ordner auflisten"""
    # Erst ".." auflösen, dann prüfen: Nichts außerhalb des Vaults ausliefern
    root = os.path.abspath(VAULT_PATH)
    filepath = os.path.abspath(os.path.join(root, filename))
    
    if filepath != root and not filepath.startswith(root + os.sep):
        abort(403)
    
    # Wenn es ein Ordner ist, zeige die .md Dateien darin
    if os.path.isdir(filepath):
        files = []
        for f in sorted(os.listdir(filepath)):
            if f.endswith('.md'):
                files.append(f)
        return render_template('folder.html', folder=filename, files=files)
    
    if not os.path.exists(filepath):
        abort(404)
    
    if filename.endswith('.md'):
        with open(filepath, 'r') as f:
            content = f.read()
        # Ordner-Pfad für Links extrahieren
        folder_path = os.path.dirname(filename) + '/' if os.path.dirname(filename) else ''
        # ERST Links konvertieren, DANN Markdown rendern!
        content = convert_obsidian_links(content, folder_path)
        html = markdown.markdown(content, extensions=['tables', 'fenced_code'])
        return render_template('page.html', title=filename.replace('.md', ''), content=html)
    else:
        return send_from_directory(VAULT_PATH, filename)


@app.route('/<path:filename>')
def static_file(filename):
    """Statische Dateien ausliefern"""
    return send_from_directory('static', filename)


if __name__ == '__main__':
    app.run(host=HOST, port=PORT, debug=False)
