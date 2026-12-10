# Specifiche Servizi Docker & Web Console (services_docker.md)

*Ultimo aggiornamento: 09 Dicembre 2026*

Questo documento elenca le caratteristiche tecniche, l'architettura SSD/HDD (spindown-safe), le porte di ascolto e i limiti di risorse di tutti gli **11 container Docker** e della console nativa attivi su **ALBIONE**.

---

## 1. Allocazione Risorse Reale (Budget 8 GB RAM — Rilevata Live)

Con tutti gli **11 container Docker attivi** più OS, Samba, SSH, Tailscale e `hd-idle`:
* **RAM Totale Usata**: **~1.8 GiB / 7.7 GiB** (**5.8 GiB disponibili** per cache I/O e picchi OCR).
* **Swap Usato**: **< 1 MB**.
* **Principio Spindown HDD USB (`hd-idle` 15 min)**: Tutti i database (PostgreSQL, MariaDB, Redis, SQLite) e le configurazioni ad alta frequenza I/O risiedono su **SSD** (`/opt/albione-docker/`), mentre gli archivi freddi/media risiedono sull'**HDD USB** (`/mnt/storage/`).

---

## 2. Stack Modulari (`/opt/albione-docker/`)

| Servizio | Container | Porta | Compose Path | Volumi SSD | Volumi HDD (`/mnt/storage`) | RAM Reale / Limite |
| :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **Filebrowser** ("ALBIONE Cloud") | `albione-filebrowser` | `8080` | `/opt/albione-docker/docker-compose.yml` | `filebrowser/{filebrowser.db,settings.json}` | `shared/` (+ `/mnt/home/users/*` SSD) | `11 MiB` / `350M` |
| **Homepage** | `albione-homepage` | `3000` | `/opt/albione-docker/docker-compose.yml` | `homepage/config/` | — | `125 MiB` / `250M` |
| **Portainer CE** | `albione-portainer` | `9443` (HTTPS) | `/opt/albione-docker/docker-compose.yml` | `portainer/` | — | `17 MiB` / `256M` |
| **Uptime Kuma** | `albione-uptime-kuma` | `3001` | `/opt/albione-docker/docker-compose.yml` | `uptime-kuma/` | — | `104 MiB` / `300M` |
| **Syncthing** | `albione-syncthing` | `8384`, `22000` | `/opt/albione-docker/docker-compose.yml` | `syncthing/config/` | `syncthing/` | `18 MiB` / `350M` |
| **Paperless-ngx** | `albione-paperless-{web,db,redis}` | `8010` | `/opt/albione-docker/paperless/docker-compose.yml` | `paperless/{pgdata,redisdata,data}` | `paperless/{media,consume,export}` | `607 MiB` / `1.68G` |
| **Nextcloud 34** | `albione-nextcloud-{app,db,redis}` | `8082` | `/opt/albione-docker/nextcloud/docker-compose.yml` | `nextcloud/{db,html}` | `nextcloud/data/` | `288 MiB` / `1.66G` |
| **Linux Cockpit** *(nativo)* | `cockpit.socket` + PCP | `9090` (HTTPS) | Servizio systemd nativo | OS `/` | Telemetria dischi | `~15 MiB` |

---

## 3. Profili & Note Operative
* **Filebrowser (`:8080`)**: 5 profili (`vixco` admin scope `/`; `laura`, `vilius`, `jonas`, `sofia` con scope `/<user>` → `Personale/` + `Famiglia/`).
* **Nextcloud (`:8082`)**: Admin `vixco` + 4 utenti famiglia (`laura`, `vilius`, `jonas`, `sofia`) nel gruppo `albione-family`, `default_phone_region=DK`, trusted domains configurati per Tailscale e LAN.
* **Paperless-ngx (`:8010`)**: Admin `vixco`, OCR `ita+eng`, `PAPERLESS_TASK_WORKERS=1`, `PAPERLESS_CONSUMER_POLLING=0` (solo `inotify` per preservare lo spindown HDD).
* **Portainer CE (`:9443`)** e **Uptime Kuma (`:3001`)**: Pronti al primo accesso browser per impostare l'account amministratore web.
