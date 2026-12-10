# ALBIONE — Specifica Tecnica & Manuale Amministratore (Master Reference)

| Campo | Valore |
| :--- | :--- |
| **Documento** | `albione_spec.md` / `albione_spec.pdf` |
| **Versione** | `1.0.0` (Stato Produzione — 100% Completato) |
| **Data Consolidamento** | `10 Dicembre 2026` |
| **Nodo** | **ALBIONE** (`albione.tail168c64.ts.net`) |
| **Utenti Target** | Laura, Vilius, Jonas, Sofia + SysAdmin `vixco` |
| **Repository GitHub** | `sunchitacanarama-wq/albione-server` *(Privato)* |

---

## 1. Identità Hardware & Tuning di Sistema

* **Piattaforma**: Apple Mac mini (Mid 2011) — Modello `Macmini5,1` / `A1347` / `MC815LL/A`
* **Numero di Serie**: `C07GD5YKDJD0`
* **CPU**: Intel Core i5-2415M (Sandy Bridge, 2 Core / 4 Thread @ 2.30 GHz)
* **Memoria RAM**: 8 GB DDR3 1333 MHz Dual-Channel (`7.7 GiB` utilizzabili, `4.0 GiB` Swap)
* **Sistema Operativo**: Ubuntu Server 24.04.1 LTS Minimal (`Kernel 6.8.0-151-generic`, headless `multi-user.target`)
* **Gestione Termica Apple SMC (`macfanctld`)**:
  * Configurazione: `/etc/macfanctl.conf` (`fan_min: 2000`, `fan_max: 5500`, `temp_avg_floor: 48°C`, `temp_avg_ceiling: 62°C`).
  * Regime tipico: ~1992 RPM a riposo, temperatura CPU 35–44 °C.
* **Tuning Headless & Durata SSD**:
  * CPU Governor: `ondemand` permanente (`/etc/default/cpufrequtils`).
  * Paging: `vm.swappiness = 10` (`/etc/sysctl.d/99-swappiness.conf`).
  * Sleep/Suspend disabilitati: `systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target`.
  * Moduli kernel in blacklist (`/etc/modprobe.d/blacklist-albione-unused.conf`): `bluetooth`, `btusb`, `snd_hda_intel`, `firewire_core`.
  * Driver Wi-Fi Broadcom BCM4331 (`14e4:4331`): modulo proprietario DKMS `wl` (`/etc/modules-load.d/wl.conf`), conflitti `b43`/`bcma`/`ssb`/`brcmsmac` in blacklist (`/etc/modprobe.d/blacklist-b43-conflict.conf`).

---

## 2. Architettura di Rete, Indirizzi IP & Sicurezza Perimetrale

### 2.1 Interfacce di Rete e Indirizzamento

| Interfaccia | Tipo / Ruolo | Indirizzo IP | Metrica / Modalità | MAC Address / Note |
| :--- | :--- | :--- | :---: | :--- |
| **`tailscale0`** | **VPN Mesh Isolata (Consigliata)** | **`100.113.80.34`** | Fisso (ovunque) | Account `sunchitacanarama@gmail.com` (`albione.tail168c64.ts.net`), condiviso con URANO via *Node Sharing*. |
| **`enp2s0f0`** | Ethernet Gigabit (Primaria LAN) | `192.168.1.252` *(DHCP)* | Metrica `100` (`optional: true`) | MAC `3c:07:54:0e:d5:cb` (Consigliata prenotazione DHCP su router). |
| **`wlp3s0`** | Wi-Fi 5 GHz (Failover LAN) | `192.168.1.202` *(DHCP)* | Metrica `600` (`optional: true`) | MAC `28:37:37:14:af:d3`, SSID `AirTies_Air4960_KY34` (boot autonomo ~35s). |

* Configurazione Netplan: `/etc/netplan/01-netplan.yaml` (`chmod 600`, modalità DHCP scelta per garantire portabilità plug-and-play su qualsiasi router/subnet futura).

### 2.2 Hardening SSH & Firewall UFW
* **SSH (`/etc/ssh/sshd_config.d/01-albione-hardened.conf`)**:
  * `PasswordAuthentication no`, `PubkeyAuthentication yes`, `PermitRootLogin no`, `X11Forwarding no`, `AllowUsers vixco`, `MaxAuthTries 4`.
  * Chiave autorizzata: `albione_ed25519` (pubblicata su `https://github.com/sunchitacanarama-wq.keys`).
  * Regola SFTP amministrativa per WinSCP (`/etc/sudoers.d/99-vixco-sftp`): `vixco` autorizzato con `sudo /usr/lib/openssh/sftp-server` (tutti gli altri comandi `sudo` richiedono password; regola Zero-NOPASSWD preservata).
* **Firewall UFW (`status: active`)**:
  * Policy default: `deny incoming`, `allow outgoing`.
  * **Isolamento Assoluto (`DENY OUT`)**: traffico in uscita bloccato verso `100.69.124.19` (CRONOS), `100.99.255.19` (MINERVA) e `100.92.243.84` (CERBERO).
  * **Ingressi autorizzati**:
    * `Anywhere on tailscale0` (VPN cifrata `sunchitacanarama@gmail.com` + Node Sharing URANO).
    * Subnet LAN `192.168.1.0/24` solo sulle porte di servizio: `22/tcp`, `139/tcp`, `445/tcp`, `137:138/udp`, `3000/tcp`, `3001/tcp`, `8010/tcp`, `8080/tcp`, `8082/tcp`, `8099/tcp`, `8384/tcp`, `9090/tcp`, `9443/tcp`, `22000/tcp+udp`, `21027/udp`.

---

## 3. Rubrica Completa Indirizzi, Porte & Servizi Web

| Servizio | Porta | URL Tailscale (Fisso) | URL LAN Wi-Fi | Tipo / Container | Scopo & Note Accesso |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **ALBIONE Control** | `8099` | `http://100.113.80.34:8099` | `http://192.168.1.202:8099` | Nativo (`albione-control.service`) | **Gestione attiva 1-clic Start/Stop/Restart** per ogni stack Docker + regolazione web Spindown HDD (`sdb`/`sdc`). Protetto HTTP Basic (`vixco`). |
| **Nextcloud 34** | `8082` | `http://100.113.80.34:8082` | `http://192.168.1.202:8082` | Docker (`albione-nextcloud-*`) | Cloud completo, app mobile foto/file, calendari. Utenti: `vixco` (admin), `laura`, `vilius`, `jonas`, `sofia` (gruppo `albione-family`, quota `100 GB`). |
| **Paperless-ngx** | `8010` | `http://100.113.80.34:8010` | `http://192.168.1.202:8010` | Docker (`albione-paperless-*`) | Archivio documenti PDF + OCR `ita+eng`. Utenti: `vixco` (admin) + `laura`, `vilius`, `jonas`, `sofia` (gruppo `albione-family`, 44 permessi doc). Ingest: `/mnt/storage/paperless/consume`. |
| **Filebrowser** | `8080` | `http://100.113.80.34:8080` | `http://192.168.1.202:8080` | Docker (`albione-filebrowser`) | *"ALBIONE Cloud"* (lingua IT). 5 profili: `vixco` (admin `/`), `laura`/`vilius`/`jonas`/`sofia` (`Personale/` + `Famiglia/`). |
| **Syncthing** | `8384` | `http://100.113.80.34:8384` | `http://192.168.1.202:8384` | Docker (`albione-syncthing`) | Sync P2P dispositivi su `/mnt/storage/syncthing` (porte dati `22000` TCP/UDP, discovery `21027` UDP). |
| **Portainer CE** | `9443` | `https://100.113.80.34:9443` | `https://192.168.1.202:9443` | Docker (`albione-portainer`) | Gestione grafica di tutti gli 11 container, stack Compose, log live e immagini. |
| **Uptime Kuma** | `3001` | `http://100.113.80.34:3001` | `http://192.168.1.202:3001` | Docker (`albione-uptime-kuma`) | Monitoraggio disponibilità, latenza e alert di tutti i servizi web di ALBIONE. |
| **Homepage** | `3000` | `http://100.113.80.34:3000` | `http://192.168.1.202:3000` | Docker (`albione-homepage`) | Dashboard web centralizzata su SSD con link Tailscale/LAN e widget CPU/RAM/SSD. |
| **Linux Cockpit** | `9090` | `https://100.113.80.34:9090` | `https://192.168.1.202:9090` | Nativo (`cockpit.socket` + PCP) | Console amministrazione Ubuntu, sensori Apple SMC, LVM/dischi, systemd e terminale web (`vixco`). |
| **Samba SMB3** | `445/139` | `\\100.113.80.34` / `smb://100.113.80.34` | `\\192.168.1.202` / `smb://192.168.1.202` | Nativo (`smbd`, `nmbd`) | Condivisioni Windows/macOS: `[Famiglia]`, `[Laura]`, `[Vilius]`, `[Jonas]`, `[Sofia]` (SMB3 cifrato). |
| **SSH / SFTP** | `22` | `ssh albione` (`100.113.80.34`) | `ssh albione-wifi` (`192.168.1.202`) | Nativo (`sshd`) | Solo utente `vixco` con chiave `albione_ed25519`. |

* **Plance HTML locali su URANO**:
  * Cockpit dedicato autonomo: `ANTIGRAVITY\ALBIONE\albione_cockpit.html`
  * Cockpit centrale integrato (tab `ALBIONE`): `ANTIGRAVITY\FAMILY_SERVER\family_server_cockpit.html`

---

## 4. Topologia Storage, Disaccoppiamento SSD/HDD & Spindown 15 Minuti

### 4.1 Dischi e Mount Permanenti (`/etc/fstab`)

| Dispositivo / Volume | Tipo & Modello | Dimensione | Label / UUID | Mount Point | Utilizzo |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `/dev/sda` (`ubuntu--lv`) | SSD Lexar NS100 256 GB (SATA III) | `98 GB` | `ext4` | **`/`** | OS Ubuntu 24.04 LTS, log, **runtime Docker `/opt/albione-docker/`** (84 GB liberi). |
| `/dev/sda` (`storage_lv`) | SSD Lexar NS100 256 GB (LVM) | `133 GB` | `ALBIONE_STORAGE` (`c9733c8f-...`) | **`/mnt/home`** | Directory private utenti (`laura` 77 GB + `jonas` 1.4 GB archivi macOS, `vilius`, `sofia`, 48 GB liberi). |
| `/dev/sdb1` | HDD Hitachi `HTS547550A9E384` (USB) | `458 GB` | `ALBIONE_DATA` (`13a0dabb-...`) | **`/mnt/storage`** | Archivio massa (`shared/`, `backups/`, `nextcloud/data/`, `paperless/{media,consume,export}`, `syncthing/`, 386 GB liberi). |
| `/dev/sdc` | HDD WD `WD10TMVW-11ZSMS5` (USB) | `931.5 GB` | Disco esterno meccanico | *(gestito da `hd-idle`)* | Incluso automaticamente nella routine di spindown a 15 min (`ROTA=1`). |

* Opzioni fstab resilienti per `/mnt/home` e `/mnt/storage`: `defaults,noatime,nofail,x-systemd.device-timeout=5s 0 2`.
* Ottimizzazione SSD: `fstrim.timer` abilitato.

### 4.2 Gestione Regolabile Spindown Dischi Meccanici Esterni (Default 15 Minuti)
Per ridurre usura, calore e consumi di **tutti i dischi meccanici esterni USB** (`sdb`, `sdc` e futuri dischi `ROTA=1`):
* **Disaccoppiamento Totale I/O su SSD**: tutti i database (PostgreSQL, MariaDB, Redis, SQLite), i log/metadati di Paperless (`/opt/albione-docker/paperless/data`), le configurazioni Docker (`/opt/albione-docker/`) e la telemetria (`health.json`) risiedono su **SSD**; Paperless usa `PAPERLESS_CONSUMER_POLLING=0` (`inotify`). Verificato `lsof +f -- /mnt/storage` → **0 file aperti sull'HDD**.
* **Utility di Gestione Regolabile (`albione-spindown`)**:
  * Script: `/usr/local/bin/albione_spindown.sh` (symlink `/usr/local/bin/albione-spindown`).
  * Configurazione master: `/etc/albione_spindown.conf` (`SPINDOWN_MINUTES=15`, `EXCLUDED_DISKS="sda"`, `LOG_FILE="/var/log/hd-idle.log"`).
  * **Regolazione istantanea**: `sudo albione-spindown set <MINUTI>` aggiorna automaticamente `/etc/albione_spindown.conf`, `/etc/default/hd-idle` (`-i <MINUTI*60> -a sda -i 0`) e `/etc/hdparm.conf` (calcolo automatico codice ATA `-S` per tutti i dischi `ROTA=1` via `by-id`), riavvia `hd-idle.service` e verifica PID/cmdline.
  * **Comandi disponibili**: `status`, `set <MINUTI>` (es. `15`, `20`, `30`, `60`), `off` (disabilita temporaneamente), `now [sdb|sdc|all]` (standby immediato).
* **Configurazione Attiva**:
  ```conf
  # /etc/albione_spindown.conf
  SPINDOWN_MINUTES=15
  EXCLUDED_DISKS="sda"
  # /etc/default/hd-idle -> HD_IDLE_OPTS="-i 900 -a sda -i 0 -l /var/log/hd-idle.log"
  ```

---

## 5. Utenti, Gruppi, Permessi & Isolamento Privacy

| Utente | UID / GID | Gruppi | Directory Privata (SSD) | Permessi Linux + ACL | Accessi Attivi |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`vixco`** | `1000 / 1000` | `sudo`, `docker`, `albione-family` | `/home/vixco` | Admin + ACL `u:vixco:rwX` | SSH (Ed25519), Cockpit, Control (`:8099`), Portainer, Kuma, Syncthing, Samba, Filebrowser (`/`), Nextcloud (Admin), Paperless (Admin) |
| **`laura`** | `1001 / 1002` | `albione-family` (`1001`) | `/mnt/home/users/laura` | `0700` + ACL `u:vixco:rwX` | Samba `[Laura]` + `[Famiglia]`, Filebrowser (`/laura`), Nextcloud (`100 GB`), Paperless (`albione-family`) |
| **`vilius`** | `1002 / 1003` | `albione-family` (`1001`) | `/mnt/home/users/vilius` | `0700` + ACL `u:vixco:rwX` | Samba `[Vilius]` + `[Famiglia]`, Filebrowser (`/vilius`), Nextcloud (`100 GB`), Paperless (`albione-family`) |
| **`jonas`** | `1003 / 1004` | `albione-family` (`1001`) | `/mnt/home/users/jonas` | `0700` + ACL `u:vixco:rwX` | Samba `[Jonas]` + `[Famiglia]`, Filebrowser (`/jonas`), Nextcloud (`100 GB`), Paperless (`albione-family`) |
| **`sofia`** | `1004 / 1005` | `albione-family` (`1001`) | `/mnt/home/users/sofia` | `0700` + ACL `u:vixco:rwX` | Samba `[Sofia]` + `[Famiglia]`, Filebrowser (`/sofia`), Nextcloud (`100 GB`), Paperless (`albione-family`) |

* **Cartella Condivisa Famiglia**: `/mnt/storage/shared` (`root:albione-family`, permessi `2770` SGID — ereditarietà automatica di gruppo).
* **Isolamento Verificato**: ogni tentativo cross-user su Linux (`su - laura -c 'ls /mnt/home/users/sofia'`) o Samba (`smbclient //localhost/Sofia -U laura`) viene respinto (`Permission denied` / `NT_STATUS_ACCESS_DENIED`).
* **Custodia Segreti**: le credenziali privilegiate `sudo` risiedono esclusivamente nel file locale protetto `ANTIGRAVITY\ALBIONE\.env` (escluso da Git); la passphrase Borg risiede in `/etc/albione_borg_passphrase` (`chmod 400`, solo `root`).

---

## 6. Architettura Stack Docker (11 Container — 1.8 GiB RAM Usati / 7.7 GiB)

Tutti i file Compose risiedono su SSD in **`/opt/albione-docker/`** in 3 stack modulari indipendenti:

1. **Core Stack** (`/opt/albione-docker/docker-compose.yml`):
   * `albione-filebrowser` (`:8080`, cap `350M`, uso `11 MiB`, `group_add: 1001`)
   * `albione-homepage` (`:3000`, cap `250M`, uso `125 MiB`)
   * `albione-portainer` (`:9443`, cap `256M`, uso `17 MiB`)
   * `albione-uptime-kuma` (`:3001`, cap `300M`, uso `104 MiB`)
   * `albione-syncthing` (`:8384`, `:22000`, `:21027`, cap `350M`, uso `18 MiB`)
2. **Paperless-ngx Stack** (`/opt/albione-docker/paperless/docker-compose.yml`):
   * `albione-paperless-web` (`:8010`, cap `1200M`, uso `572 MiB`, 1 worker / 1 thread, OCR `ita+eng`, `data/` su SSD, `media`/`consume`/`export` su HDD)
   * `albione-paperless-db` (`postgres:16-alpine`, SSD `pgdata`, cap `350M`, uso `32 MiB`)
   * `albione-paperless-redis` (`redis:7-alpine`, SSD `redisdata`, cap `128M`, uso `3.5 MiB`)
3. **Nextcloud Stack** (`/opt/albione-docker/nextcloud/docker-compose.yml`):
   * `albione-nextcloud-app` (`:8082`, `nextcloud:stable-apache`, SSD `html` + HDD `data/`, cap `1024M`, uso `166 MiB`)
   * `albione-nextcloud-db` (`mariadb:10.11`, SSD `db`, cap `512M`, uso `117 MiB`)
   * `albione-nextcloud-redis` (`redis:7-alpine`, cap `128M`, uso `4.6 MiB`)

---

## 7. Backup Cifrato (BorgBackup), Monitoraggio Zero-Token & GitHub

### 7.1 Backup Cifrato Indipendente (`BorgBackup 1.2.8`)
* **Repository**: `/mnt/storage/backups/borg-repo` (cifratura `repokey-blake2`, passphrase in `/etc/albione_borg_passphrase` `chmod 400`).
* **Script & Timer**: `/usr/local/bin/albione_backup.sh` schedulato da `albione-backup.timer` ogni notte alle **03:30 AM** (`Nice=19`, `IOSchedulingPriority=7`, `Persistent=true`).
* **Sorgenti protette**: `/mnt/home/users`, `/mnt/storage/shared`, `/opt/albione-docker`, `/etc`.
* **Retention & Compattazione**: `--keep-daily=7`, `--keep-weekly=4`, `--keep-monthly=12` + `borg compact`.
* **Collaudo Disaster Recovery**: verificati 9 archivi giornalieri consecutivi (`83.50 GB` originali → `49 GB` cifrati/deduplicati su disco) ed estrazione dry-run con verifica **SHA-256 `MATCH=YES`**.

### 7.2 Monitoraggio Locale "Zero-Token"
* **Script & Timer**: `/usr/local/bin/albione_health.sh` schedulato ogni **5 minuti** da `albione-health.timer` (costo token = 0).
* **Output**:
  * Stato JSON su SSD: `/opt/albione-docker/homepage/config/health.json` (temperature CPU, RAM, load, dischi, stato `ssh`/`samba`/`docker`/`macfanctld`/`tailscale`).
  * Log circolare protettivo (max 1000 righe): `/var/log/albione_health.log`.

### 7.3 Integrazione GitHub & Chiavi SSH
* **Account**: `sunchitacanarama-wq` (`sunchitacanarama@gmail.com`).
* **Repository Privato**: `git@github-albione:sunchitacanarama-wq/albione-server.git` (contiene documentazione, `albione_cockpit.html` e 23 file sanitizzati in `system_configs/`, senza alcun segreto).
* **Distribuzione Chiave Pubblica**: `https://github.com/sunchitacanarama-wq.keys` (`ssh-import-id gh:sunchitacanarama-wq`).

---

## 8. Comandi Rapidi di Amministrazione (Cheat Sheet)

```bash
# Accesso SSH da URANO (via Tailscale fisso / LAN Wi-Fi)
ssh albione
ssh albione-wifi

# Telemetria istantanea & gestione regolabile spindown HDD USB
ssh albione "cat /opt/albione-docker/homepage/config/health.json"
ssh albione "sudo albione-spindown status"
ssh albione "sudo albione-spindown set 15"     # Regola timeout (es. 15, 20, 30, 60 min)
ssh albione "sudo albione-spindown now all"    # Standby immediato dischi meccanici
ssh albione "sudo albione-spindown off"        # Disabilita temporaneamente spindown

# Gestione dei 3 stack Docker
ssh albione "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'"
ssh albione "docker stats --no-stream"
cd /opt/albione-docker && docker compose up -d
cd /opt/albione-docker/paperless && docker compose up -d
cd /opt/albione-docker/nextcloud && docker compose up -d

# Gestione utenti Nextcloud & Paperless-ngx
docker exec -u www-data albione-nextcloud-app php occ user:list
docker exec -u www-data albione-nextcloud-app php occ user:resetpassword <utente>
docker exec -u www-data albione-nextcloud-app php occ user:setting <utente> files quota "100 GB"
docker exec -it albione-paperless-web python3 manage.py changepassword <utente>

# Verifica archivi BorgBackup & ripristino file di emergenza
sudo bash -c "export BORG_PASSPHRASE=\$(cat /etc/albione_borg_passphrase); \
  borg list /mnt/storage/backups/borg-repo"
cd /tmp && sudo bash -c "export BORG_PASSPHRASE=\$(cat /etc/albione_borg_passphrase); \
  borg extract /mnt/storage/backups/borg-repo::<ARCHIVIO> \
  mnt/home/users/laura/<PERCORSO>"

# Verifica Samba & UFW
sudo testparm -s && sudo systemctl status smbd nmbd
sudo ufw status verbose

# Import chiave pubblica SSH su nuova installazione Ubuntu
ssh-import-id gh:sunchitacanarama-wq
```
