# AGENTS.md — Utdrikningslag

## Prosjekt
Nettside for bildedeling fra utdrikningslag. Python/Flask + SQLite + Bootstrap 5.

## Konvensjoner
- Norsk på UI, engelsk i kode (variabler, funksjoner, kommentarer)
- Bootstrap 5 for layout — ingen eksterne JS-rammeverk
- 4 spaces indentation, single quotes for strings
- Snake_case for variabler/funksjoner, PascalCase for klasser
- Passord hashes med Werkzeug, UUID som filnavn på disk
- Thumbnails genereres ved opplasting (300px), originals bevares for nedlasting
- Ruter i `app/routes/` — auth.py, main.py, admin.py
- Templates i `app/templates/` — base.html arves av alle
- Bilder lagres i `photos/`, SQLite i `instance/`

## Kjøring lokalt
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py --debug
# -> http://127.0.0.1:5000
```

## Deploy til server
```bash
rsync -avz --delete \
    --exclude='.git/' --exclude='photos/' --exclude='instance/' --exclude='venv/' \
    ./ root@spillserver:/srv/utdrikningslag/
```

## Sette opp på server (første gang)
```bash
ssh even@spillserver

# Installer avhengigheter
sudo apt update && sudo apt install -y python3-venv python3-pip

# Opprett venv og installer Python-pakker
cd /srv/utdrikningslag
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Kopier systemd-tjeneste for appen
sudo cp deploy/utdrikningslag.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable utdrikningslag
sudo systemctl start utdrikningslag

# Sett opp Cloudflare Tunnel
cloudflared tunnel login
cloudflared tunnel create utdrikningslag
cloudflared tunnel route dns utdrikningslag vidrekkerutole.no
cloudflared tunnel route dns utdrikningslag www.vidrekkerutole.no

# Opprett config.yml
nano ~/.cloudflared/config.yml
# → tunnel: utdrikningslag
# → credentials-file: /home/even/.cloudflared/<filnavn>.json
# → ingress: hostname... service: http://localhost:8000

# Installer tunnel som systemd-tjeneste
cloudflared tunnel install utdrikningslag
sudo systemctl enable cloudflared-tunnel-utdrikningslag
sudo systemctl start cloudflared-tunnel-utdrikningslag
```

## Oppdatere appen etter endringer
```bash
rsync -avz --delete \
    --exclude='.git/' --exclude='photos/' --exclude='instance/' --exclude='venv/' \
    ./ root@spillserver:/srv/utdrikningslag/
ssh even@spillserver "sudo systemctl restart utdrikningslag"
```

## Standard admin
Opprettes automatisk ved første kjøring.  
Brukernavn: `admin`  
Passord: settes via miljøvariabel `ADMIN_PASSWORD` (fallback: `admin`)
