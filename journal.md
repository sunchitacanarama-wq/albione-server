# Diario di Bordo - Progetto ALBIONE (journal.md)

*Ultimo aggiornamento: 10 Dicembre 2026*

Questo diario traccia in modo puntuale le decisioni architetturali, lo stato dei componenti, le checklist operative e gli avanzamenti per il server autonomo **ALBIONE** (Mac Mini A1347 per Laura, Vilius, Jonas e Sofia).

---

## 1. Stato Generale e Milestone

- [x] **Adozione Linea Guida Generale (22/11/2026)**:
  - Fissato il prompt di sistema architetturale in [prompt-server_albione.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/prompt-server_albione.md).
  - Regola di isolamento assoluto da CRONOS, MINERVA, CERBERO e URANO formalizzata.
- [x] **Censimento Hardware e Registro di Rete (22/11/2026)**:
  - Identificazione esatta da numero di serie (`C07GD5YKDJD0` / `DJD0`): **Apple Mac mini (Mid 2011) - Macmini5,1 - A1347 - MC815LL/A**.
  - Specifiche validate: CPU Intel Core i5-2415M (Sandy Bridge, 2C/4T @ 2.3 GHz), GPU Intel HD 3000, 8 GB DDR3 1333 MHz (2x 4GB SO-DIMM Dual-Channel), SSD Lexar 256 GB con bus nativo SATA III 6.0 Gb/s.
  - Interfacce: Gigabit Ethernet Broadcom BCM57765, 4x USB 2.0, 1x Thunderbolt 1 (10 Gbps), 1x FireWire 800, 1x HDMI 1.4, SDXC.
  - Aggiornamento dei registri [hw_albione.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/hw_albione.md) e [albione-data_sheet.txt](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione-data_sheet.txt).
  - Raccomandazione OS definitiva: **Ubuntu Server 24.04 LTS Minimal** (per piena compatibilità del driver grafico i915 Sandy Bridge e del chip Apple SMC / `macfanctld`).
- [x] **Guida Operativa Chiavi SSH e GitHub (22/11/2026)**:
  - Redatta la guida tecnica completa in [github_key_gen.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/github_key_gen.md) per l'account `sunchitacanarama@gmail.com`.
  - Compilato ed esportato il documento formattato a 2 pagine in [github_key_gen.pdf](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/github_key_gen.pdf).
  - Trattati: generazione chiavi Ed25519, registrazione GitHub, configurazione `~/.ssh/config`, collaudo `ssh -T git@github.com` e distribuzione su ALBIONE via endpoint `.keys` e `ssh-import-id`.
- [x] **Accesso Diretto SSH da URANO con Chiave Ed25519 (22/11/2026)**:
  - Risolto blocco passphrase letterale sulla chiave client locale `albione_ed25519`.
  - Accesso remoto stabilito con successo da URANO ad ALBIONE (`192.168.1.252`).
  - Ispezione completa a runtime: Linux Kernel `6.8.0-151-generic`, CPU Intel Core i5-2415M (Temp: 45°C), RAM libera: 6.5 GiB / 7.7 GiB, Storage LVM `ubuntu-vg` (100 GB allocati a `/`, ~135 GB disponibili per `/mnt/storage`).
  - Scheda Wi-Fi confermata: Broadcom BCM4331 (`14e4:4331`) su bus `03:00.0`.
- [x] **Configurazione Credenziali di Automazione .env (/learn) (22/11/2026)**:
  - Creato file protetto [ALBIONE/.env](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/.env) e template [.env.example](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/.env.example) per custodia credenziali sudo di `vixco`.
  - Esclusione da Git verificata in `.gitignore`.
  - Abilitata esecuzione remota autonoma dei task privilegiati tramite `sudo -S` preservando la sicurezza password attiva su Linux.
- [x] **Attivazione e Collaudo Wi-Fi Broadcom BCM4331 (22/11/2026)**:
  - Risolto conflitto hardware del modulo open-source `b43` su bus `03:00.0`.
  - Installato e compilato driver proprietario DKMS `bcmwl-kernel-source` (modulo `wl`).
  - Creata configurazione `/etc/netplan/02-wifi.yaml` per interfaccia `wlp3s0` su rete `AirTies_Air4960_KY34` (5 GHz, AP `A0:2D:13:48:B2:CC`) con credenziali salvate in Netplan protetto (`chmod 600`).
  - **Collaudo Failover Cavo Scollegato RIUSCITO**: con cavo Ethernet disconnesso, il routing è commutato istantaneamente su `wlp3s0` (`192.168.1.203`), latenza internet $5.6\text{ ms}$ (0% packet loss), accesso SSH operativo senza interruzioni.
- [x] **Consolidamento Permanente Dual-Link & Reboot Test da Wi-Fi (22/11/2026)**:
  - Consolidata configurazione definitiva in `/etc/netplan/01-netplan.yaml` (`optional: true` su entrambe le schede, metriche 100 Ethernet e 600 Wi-Fi).
  - Configurato `/etc/modprobe.d/blacklist-b43-conflict.conf` per bloccare `b43`, `bcma`, `ssb`, `brcmsmac`.
  - Configurato autoload modulo `wl` in `/etc/modules-load.d/wl.conf`.
  - Eseguito aggiornamento `update-initramfs -u` sul kernel `6.8.0-151-generic`.
  - Disabilitato lo sleep/suspend di sistema (`systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target`).
  - **Reboot Test a Freddo con solo Wi-Fi SUPERATO**: eseguito `sudo reboot` senza cavo Ethernet. Riavvio completato in ~35s, associazione automatica ad `AirTies_Air4960_KY34`, IP `192.168.1.203` rinnovato, instradamento predefinito attivo, SSH e ping operativi con 0% packet loss.
  - Rimossi script di installazione temporanei da `/home/vixco/` a tutela della sicurezza delle credenziali.
  - Salvati i profili in `~/.ssh/config` su URANO: `albione`, `albione-eth` (`192.168.1.252`), `albione-wifi` (`192.168.1.203`).
- [x] **Redazione Punch List Operativa e Shutdown Pulito (22/11/2026)**:
  - Creata la punch list completa [punch_list.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/punch_list.md) suddivisa in 10 macro-fasi e 64 sotto-azioni atomiche con tracciamento percentuali di completamento (17.2% completato, Fase 1 100%).
  - Eseguito `shutdown -h now` via SSH su ALBIONE; confermato arresto hardware completo (ping: `False`) per permettere lo spostamento fisico sicuro della macchina.
- [x] **Fase 2: Gestione Termica Apple SMC & Tuning Headless (22/11/2026)**:
  - Installati `macfanctld`, `lm-sensors`, `cpufrequtils`; modulo kernel `applesmc` attivo con 38 sensori termici.
  - Configurato `/etc/macfanctl.conf` (`fan_min: 2000`, `fan_max: 5500`, `temp_avg_floor: 48`, `temp_avg_ceiling: 62`); ventola operativa a ~1992 RPM a riposo.
  - Impostato governor CPU `ondemand` permanente su tutti i core logici.
  - Configurato `vm.swappiness = 10` permanente in `/etc/sysctl.d/99-swappiness.conf`.
  - Disattivati moduli kernel non necessari (`bluetooth`, `btusb`, `snd_hda_intel`, `firewire_core`).
- [x] **Fase 3: Storage LVM & Montaggio Permanente `/mnt/home` (22/11/2026)**:
  - Ispezionato Volume Group `ubuntu-vg` (235.42 GB totali, 135.42 GB liberi).
  - Creato Logical Volume `storage_lv` allocando il 100% dello spazio libero residuo (135.42 GB) formattato `ext4`.
  - Riassegnato mount permanente su `/mnt/home` (aggiornato `/etc/fstab`) per ospitare i dati e profili utente ad alta velocità su SSD (133 GB netti, 126 GB liberi).
  - Directory `/mnt/storage` liberata e predisposta per il nuovo volume dedicato `/dev/sdb` (500 GB).
- [x] **Avvio Messa in Sicurezza Archivio macOS 59 GB (22/11/2026)**:
  - Ispezionato disco `/dev/sdb` (Hitachi 500 GB); rilevati 59 GB di dati unici (31 GB Foto, 4.8 GB Documenti, Scrivania e cartella Jonas).
  - Creato ed avviato il servizio systemd supervisionato `mac-migration.service` (`/usr/local/bin/migrate_laura_data.sh`) per il trasferimento atomico `rsync` dei 59 GB verso `/mnt/home/users/laura/mac_archive` e `/mnt/home/users/jonas/mac_archive` su SSD interno.
  - Velocità di trasferimento costante rilevata a ~22 MB/s, con logging in `/var/log/mac_migration.log`.
  - Al termine della copia, `sdb` verrà formattato ext4 come nuovo volume `/mnt/storage`.
- [x] **Fase 4: Configurazione Utenti, Gruppi e Permessi di Isolamento (22/11/2026)**:
  - Creato gruppo comune `albione-family` (GID `1001`) con `vixco` inserito come amministratore.
  - Creati gli account UNIX personali per `laura`, `vilius`, `jonas` e `sofia` con relative credenziali iniziali.
  - Create cartelle private `/mnt/storage/users/{laura,vilius,jonas,sofia}` con permessi `700` (`rwx------`). Test di isolamento superato (accesso bloccato tra utenti diversi).
  - Creata cartella comune `/mnt/storage/shared` con proprietà `root:albione-family` e permessi `2770` SGID (`rwxrws---`).
  - Creati symlink `~/storage` e `~/shared` in ciascuna home directory e registrata la specifica in [users_and_shares.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/users_and_shares.md).
- [x] **Completamento Messa in Sicurezza Dati e Formattazione `/dev/sdb` (28/11/2026)**:
  - Verificato archivio dati migrato su SSD interno `/mnt/home` (77 GB su `laura/mac_archive`, 1.4 GB su `jonas/mac_archive`) con permessi 700.
  - Smontato `/mnt/mac_hd` ed eliminata directory temporanea.
  - Cancellate tutte le vecchie partizioni Apple HFS+ tramite `wipefs -a /dev/sdb`.
  - Creata nuova tabella partizioni GPT con partizione primaria unica 100% (`/dev/sdb1`).
  - Formattato filesystem `ext4` con etichetta `ALBIONE_DATA` (UUID: `13a0dabb-1980-440c-aea0-a472396a4281`).
  - Registrato mount permanente in `/etc/fstab` con opzioni di resilienza `defaults,noatime,nofail,x-systemd.device-timeout=5s 0 2`.
  - Montato con successo su **`/mnt/storage`** (spazio netto disponibile: **435 GB liberi**).
  - Create directory `/mnt/storage/shared` (proprietà `root:albione-family`, permessi `2770` SGID) e `/mnt/storage/backups` (permessi `750`).
- [x] **Fase 5: Hardening Sicurezza di Rete, SSH & Firewall UFW (28/11/2026)**:
  - Disabilitata autenticazione con password per SSH (`PasswordAuthentication no`, rimossa direttiva contrastante di cloud-init); abilitate esclusivamente chiavi Ed25519 con restrizione `AllowUsers vixco` e `PermitRootLogin no`.
  - Collaudo SSH superato: accesso con chiave Ed25519 garantito, tentativo di accesso con sola password rigettato (`Permission denied (publickey)`).
  - Inizializzato firewall UFW (`default deny incoming`, `default allow outgoing`).
  - Whitelist applicata rigorosamente alla sola subnet LAN `192.168.1.0/24` per le porte 22 (SSH), 445/139 (Samba), 137-138/udp (NetBIOS), 9090 (Cockpit), 8080 (Filebrowser), 3000 (Homepage).
  - Regole esplicite di blocco/isolamento attive verso i nodi esterni (CRONOS, MINERVA, CERBERO). UFW attivo al boot.
- [x] **Fase 6: File Sharing Samba (SMB) Multi-Utente (28/11/2026)**:
  - Installati pacchetti ufficiali `samba` e `smbclient` (versione Samba 4.19.5).
  - Configurato `/etc/samba/smb.conf` con protocollo forzato SMB3, cifratura SMB abilitata, esclusione code di stampa per ottimizzazione RAM.
  - Creata share `[Famiglia]` su `/mnt/storage/shared` (sul nuovo HDD 500GB) accessibile con permessi di gruppo `albione-family` (`0660` / `2770`).
  - Create share riservate `[Laura]`, `[Vilius]`, `[Jonas]`, `[Sofia]` su `/mnt/home/users/<user>` con permessi `0700` (`valid users = <user>, vixco`).
  - Popolato il database `passdb.tdb` con `smbpasswd` per tutti gli utenti.
  - Collaudo funzionale superato: `laura` accede regolarmente a `[Laura]` (incluso `mac_archive`) e `[Famiglia]`; tentativo di accesso su `[Sofia]` bloccato istantaneamente con `NT_STATUS_ACCESS_DENIED`. Servizi `smbd` e `nmbd` abilitati e attivi al boot.
- [x] **Fase 7: Containerizzazione Docker (8 GB RAM Budget) (28/11/2026)**:
  - Installato Docker CE ufficiale (v29.10.1) e Docker Compose Plugin (v5.8.1). Aggiunto `vixco` al gruppo `docker`.
  - Predisposta struttura persistente `/mnt/storage/docker/` con permessi `vixco:vixco`.
  - Cockpit installato nativo su porta `9090` con Performance Co-Pilot per telemetria CPU/RAM/dischi senza virtualizzazione.
  - Deployato container `albione-filebrowser` su porta `8080` montato su `/mnt/home/users` e `/mnt/storage/shared` (limite 350 MB RAM, consumo effettivo 11 MB).
  - Deployato container `albione-homepage` su porta `3000` con dashboard servizi (limite 250 MB RAM, consumo effettivo 109 MB).
  - Collaudo funzionale superato: porte 9090, 8080 e 3000 rispondono `200 OK`, container in stato `healthy`, restart automatico configurato.
- [x] **Fase 8: Strategia di Backup Cifrato (BorgBackup) (28/11/2026)**:
  - Installato `borgbackup 1.2.8` nativo e generata passphrase in `/etc/albione_borg_passphrase`.
  - Inizializzato repository cifrato `repokey-blake2` su `/mnt/storage/backups/borg-repo`.
  - Deployato script `/usr/local/bin/albione_backup.sh` con compressione lz4, retention automatica (7 daily, 4 weekly, 12 monthly) e compattazione.
  - Schedulato timer `albione-backup.timer` alle 03:30 AM (persistent: true). Primo backup completo avviato.
- [x] **Fase 9: Monitoraggio Continuo Locale "Zero-Token" (28/11/2026)**:
  - Sviluppato e deployato script `/usr/local/bin/albione_health.sh` a costo zero token: monitora temperature CPU/SMC, carico, RAM, spazio dischi e stato dei servizi (SSH, Samba, Docker, macfanctld, Tailscale).
  - Generazione automatica dello stato JSON compatto in `/mnt/storage/docker/homepage/config/health.json` e rotazione log a 1000 righe su `/var/log/albione_health.log`.
  - Attivato timer systemd `albione-health.timer` con frequenza di esecuzione ogni 5 minuti.
- [x] **Fase 10: Documentazione Architetturale Completa e Consegna (28/11/2026)**:
  - Redatta specifica tecnica completa in [albione_architecture.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_architecture.md).
  - Redatto manuale operativo di amministrazione in [albione_setup_guide.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_setup_guide.md).
  - Redatta scheda tecnica container e allocazione RAM in [services_docker.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/services_docker.md).
  - Redatto piano di Disaster Recovery e ripristino in [albione_backup_plan.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_backup_plan.md).
  - Formalizzato registro utenti, quote e permessi in [users_and_shares.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/users_and_shares.md).
- [x] **Ottimizzazione Energetica: Spindown Dischi Meccanici Esterni 15 min & Disaccoppiamento SSD (06/12/2026)**:
  - Migrati i file runtime Docker (`docker-compose.yml`, `filebrowser.db`, `homepage/config`, `health.json`) da `/mnt/storage/docker` (HDD USB) all'SSD interno `/opt/albione-docker` (modello MINERVA) azzerando gli accessi I/O periodici su `/dev/sdb` (verificato `lsof`: 0 file aperti su `/mnt/storage`).
  - Installato e attivato `hd-idle` (`/etc/default/hd-idle`: `HD_IDLE_OPTS="-i 900 -a sda -i 0 -l /var/log/hd-idle.log"`): tutti i dischi meccanici esterni USB (`sdb` e futuri dischi collegati) entrano in standby dopo **15 minuti (900s)** di inattività; SSD `sda` escluso.
  - Aggiunta regola complementare in `/etc/hdparm.conf` su `/dev/disk/by-id/usb-Hitachi_HTS547550A9E384_235678C218CA-0:0` (`spindown_time = 180`).
  - Collaudato spindown reale tramite `hd-idle -t sdb` (`EXIT=0`) e verificato PID/cmdline del demone.
- [x] **Completamento Task 7.8, 7.9, 7.10 & Task 8.6 Dry-Run Borg (06/12/2026)**:
  - **Filebrowser ("ALBIONE Cloud") & ACL POSIX**: Installato `acl`, applicate ACL `u:vixco:rwX` su `/mnt/home/users/*` e `/mnt/storage/shared` mantenendo l'isolamento Linux cross-user (`laura` su `sofia` → `Permission denied`). Creati i 5 profili in `filebrowser.db` (`vixco` admin, `laura`, `vilius`, `jonas`, `sofia` con viste virtuali `Personale/` + `Famiglia/`), collaudati via API login.
  - **Homepage (`:3000`)**: Aggiornata con collegamenti Tailscale (`100.113.80.34`) + LAN Wi-Fi (`192.168.1.202`) e monitoraggio limitato ai soli mount SSD.
  - **Cockpit HTML Dedicato & Centrale**: Creata la plancia [albione_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_cockpit.html) e integrata la vista `🍎 ALBIONE` in [family_server_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/FAMILY_SERVER/family_server_cockpit.html) (con backup preventivo Regola 6 `family_server_cockpit-last.html` + `BACKUP/family_server_cockpit-20261206-162433.html`).
  - **BorgBackup Dry-Run (8.6)**: Verificati 9 archivi giornalieri consecutivi (`2026-11-28` → `2026-12-06`); estrazione di collaudo superata con SHA-256 `MATCH=YES`.
  - **Rete DHCP (Opzione A)**: Confermato DHCP su Netplan e aggiornato alias `albione-wifi` in `~/.ssh/config` a `192.168.1.202`.
- [x] **Provisioning Completo & Verifica Live 5×5 Utenti Famiglia (10/12/2026)**:
  - Creati i 4 account famiglia (`laura`, `vilius`, `jonas`, `sofia`) su **Paperless-ngx (`:8010`)** nel gruppo Django `albione-family` (44 permessi documentali/tag/corrispondenti/note, non-staff).
  - Impostata quota **100 GB** per ciascun familiare su **Nextcloud 34 (`:8082`)** nel gruppo `albione-family`.
  - Eseguito test live di autenticazione su tutta la matrice **5 utenti × 5 servizi** (`Ubuntu`, `Samba SMB3`, `Filebrowser :8080`, `Nextcloud :8082`, `Paperless-ngx :8010`): esito **25/25 OK**. Servizi infrastrutturali (`SSH`, `Cockpit`, `ALBIONE Control :8099`, `Portainer`, `Uptime Kuma`, `Syncthing`) mantenuti riservati al solo `vixco`.
  - Aggiornati [users_and_shares.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/users_and_shares.md) (v2.0.0) e [albione_spec.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_spec.md).
- [x] **Pannello Web Gestione Attiva Docker & Spindown (`albione-control.service`, porta `8099` — 10/12/2026)**:
  - Deployato servizio systemd nativo Python (`/usr/local/bin/albione_control.py`, ~21 MB RAM, protetto HTTP Basic `vixco`, UFW LAN `8099/tcp` + `tailscale0`).
  - Permette avvio/spegnimento/riavvio 1-clic per intero stack logico (`Nextcloud` 3 container, `Paperless-ngx` 3 container, `Filebrowser`, `Syncthing`, `Portainer`, `Uptime Kuma`, `Homepage`) + regolazione grafica Spindown HDD USB (`10/15/20/30/60 min / OFF / Standby Ora`).
  - Attivati indicatori live di stato Docker (`RUNNING/HEALTHY`) su tutti i bottoni di **Homepage (`:3000`)** tramite socket `/var/run/docker.sock:ro` (`PGID=987`) e aggiunta card diretta a `:8099`.
  - Collaudato End-to-End (`401` senza auth, `200` con `vixco`, `STOP` → `exited` e `START` → `running` su Syncthing).
- [x] **Gestione Regolabile Spindown Dischi Meccanici (`albione-spindown`, default 15 min — 10/12/2026)**:
  - Intercettato via `lsof` il blocco spindown introdotto da `celerybeat` su `/mnt/storage/paperless/data`: migrato `paperless/data` su SSD (`/opt/albione-docker/paperless/data`), ripristinando **0 file aperti** su `/mnt/storage`.
  - Creata utility regolabile `/usr/local/bin/albione_spindown.sh` (symlink `albione-spindown`) + `/etc/albione_spindown.conf` (`SPINDOWN_MINUTES=15`, `EXCLUDED_DISKS="sda"`): gestisce dinamicamente `hd-idle` e `/etc/hdparm.conf` su tutti i dischi meccanici `ROTA=1` (rilevati `sdb` Hitachi 500 GB e `sdc` WD 1 TB).
  - Collaudata regolazione live (`set 20` → `set 15` → `now all`: standby OK su `sdb` e `sdc`). Aggiornati `albione_spec.md`/`.pdf`, `albione_setup_guide.md`, `services_docker.md`, `albione_cockpit.html` e repo GitHub.
- [x] **Redazione Documento Tecnico Master Amministratore (09/12/2026)**:
  - Redatto [albione_spec.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_spec.md) e compilato il documento impaginato [albione_spec.pdf](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_spec.pdf) (ReportLab A4) contenente la rubrica completa di tutti gli indirizzi Tailscale/LAN, porte, hardware, dischi, spindown 15 min, utenti/ACL, 11 container Docker, BorgBackup/DR, monitoraggio Zero-Token, GitHub/SSH e cheat sheet comandi amministratore.
- [x] **Espansione Completa Stack Docker (11 Container Attivi — 09/12/2026)**:
  - Aperte porte UFW LAN (`9443`, `3001`, `8384`, `22000`, `21027`, `8010`, `8082`).
  - Deployati e collaudati 5 nuovi servizi (9 nuovi container) in struttura modulare spindown-safe su `/opt/albione-docker/`:
    * **Portainer CE (`:9443`)** — 17 MiB RAM, HTTP 200.
    * **Uptime Kuma (`:3001`)** — 104 MiB RAM, HTTP 200 (`healthy`).
    * **Syncthing (`:8384` + `22000`)** — 18 MiB RAM, HTTP 200, dati su `/mnt/storage/syncthing`.
    * **Paperless-ngx (`:8010`)** — 607 MiB totali (`web`+`postgres:16`+`redis:7`), OCR `ita+eng`, DB su SSD, archivio su `/mnt/storage/paperless`, `CONSUMER_POLLING=0`, HTTP 200 (`healthy`), admin `vixco`.
    * **Nextcloud 34 (`:8082`)** — 288 MiB totali (`apache`+`mariadb:10.11`+`redis:7`), DB+app su SSD, `data/` su `/mnt/storage/nextcloud/data`, admin `vixco` + 4 utenti famiglia (`laura`, `vilius`, `jonas`, `sofia`) nel gruppo `albione-family`.
  - RAM totale del server con tutti gli 11 container attivi: **1.8 GiB / 7.7 GiB** (**5.8 GiB disponibili**).
  - Aggiornati Homepage (`:3000`), [albione_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_cockpit.html), [family_server_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/FAMILY_SERVER/family_server_cockpit.html) (con backup Regola 6), [services_docker.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/services_docker.md) e pushato aggiornamento su GitHub `sunchitacanarama-wq/albione-server`.
- [x] **Task 1.12 GitHub Repository & Distribuzione Chiavi SSH (09/12/2026 — PROGETTO 100% COMPLETATO)**:
  - Autenticazione SSH verificata su GitHub per l'account **`sunchitacanarama-wq`** (`sunchitacanarama@gmail.com`) tramite alias dedicato `github-albione` in `~/.ssh/config`.
  - Collaudato endpoint pubblico `https://github.com/sunchitacanarama-wq.keys` e comando `ssh-import-id gh:sunchitacanarama-wq` su ALBIONE; rimosso duplicato in `~/.ssh/authorized_keys`.
  - Esportati 21 file vitali di configurazione sanitizzati in `system_configs/` (password Wi-Fi oscurata, `.env` e `gmail.txt` esclusi via `.gitignore`) e pushato il repository privato **`sunchitacanarama-wq/albione-server`**. Punch list conclusa al **100% (72/72 task)**.

---

## 2. Checklist Operativa per Fasi

| Fase | Descrizione | Stato |
| :--- | :--- | :--- |
| **Step 1** | Preparazione OS Linux Headless (Debian 12 / Ubuntu 24.04 minimal) | **Completato (22/11/2026)**: Ubuntu Server installato, connettività IP `192.168.1.252` e Wi-Fi `192.168.1.203` failover, login SSH Ed25519 convalidato |
| **Step 2** | Ottimizzazione Termica (`macfanctld`), CPU Governor & Blacklist Moduli | **Completato (22/11/2026)**: `macfanctld` attivo (2000-5500 RPM), CPU governor `ondemand`, swappiness 10, blacklist moduli superflui |
| **Step 3** | Storage, Partizionamento SSD Lexar 256GB & Fstab (`/mnt/storage`) | **Completato (22/11/2026)**: Creato LV `storage_lv` (135.4 GB), formattato ext4 `ALBIONE_STORAGE`, mount fstab su `/mnt/storage`, abilitato `fstrim.timer` |
| **Step 4** | Utenti (Laura, Vilius, Jonas, Sofia, `vixco` admin) e Permessi `700` / `2770` | **Completato (22/11/2026)**: Creati utenti, gruppo `albione-family`, cartelle private 700 e cartella condivisa 2770 collaudata |
| **Step 5** | Hardening Sicurezza di Rete, SSH Ed25519 & Firewall UFW | **Completato (28/11/2026)**: SSH sole chiavi Ed25519 (`AllowUsers vixco`), UFW attivo con `DENY OUT` verso CRONOS/MINERVA/CERBERO, Tailscale isolato `100.113.80.34` |
| **Step 6** | Configurazione Samba SMB Multi-Utente con quote e isolamento | **Completato (28/11/2026)**: SMB3 cifrato, `[Famiglia]` + 4 share private `0700`, isolamento cross-user verificato |
| **Step 7** | Deploy Docker (11 container + Cockpit + ALBIONE Control) | **Completato (09–10/12/2026)**: Stack modulare su SSD `/opt/albione-docker/`, 5×5 utenti attivi e collaudati (25/25 OK), gestione 1-clic `:8099` |
| **Step 8** | Configurazione BorgBackup indipendente e cifrato | **Completato (28/11–06/12/2026)**: Borg `1.2.8` (`repokey-blake2`) alle 03:30 AM, 9 archivi + dry-run SHA-256 `MATCH=YES` |
| **Step 9** | Script locali di monitoraggio continuo "Zero-Token" & Spindown | **Completato (28/11–10/12/2026)**: `albione_health.sh` ogni 5 min + `albione-spindown` regolabile 15 min (`sdb` + `sdc`) |
