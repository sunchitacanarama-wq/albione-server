# Punch List Operativa: Progetto Server ALBIONE

| Documento | Versione | Data Creazione / Aggiornamento | Stato Generale | Avanzamento Complessivo |
| :--- | :--- | :--- | :--- | :--- |
| `punch_list.md` | 2.0.0 | 2026-12-09 | Tutte le 10 Fasi Completate al 100% (incluso GitHub `albione-server` & `.keys`) | **100.0%** (72/72 Task Conclusi) |

---

## 📊 Cruscotto di Avanzamento per Fasi

```
[███████████████████████████████████████████████] 100.0% Completato Totale (72/72)
```

| Fase | Descrizione Area Operativa | Task Totali | Completati | Rimanenti | % Completamento | Stato |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Fase 1** | **Identificazione Hardware, Rete Dual-Link, SSH & GitHub** | 12 | 12 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 2** | **Gestione Termica Apple SMC & Tuning Headless** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 3** | **Sottosistema Storage LVM & Mount `/mnt/home`** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 3.B** | **Migrazione Dati macOS & Formattazione Disco `/mnt/storage`** | 4 | 4 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 4** | **Utenti, Gruppi e Permessi di Isolamento** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 5** | **Hardening Sicurezza di Rete, SSH & Firewall UFW** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 6** | **File Sharing Samba (SMB) Multi-Utente** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 7** | **Containerizzazione Docker & Cockpit HTML Dashboard** | 10 | 10 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 8** | **Strategia di Backup Cifrato (BorgBackup)** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 9** | **Monitoraggio Continuo Locale "Zero-Token"** | 4 | 4 | 0 | **100%** | ✅ **COMPLETATO** |
| **Fase 10** | **Documentazione Architetturale Completa e Consegna** | 6 | 6 | 0 | **100%** | ✅ **COMPLETATO** |
| **TOTALE** | **Tutte le Aree di Progetto** | **72** | **72** | **0** | **100.0%** | ✅ **COMPLETATO AL 100%** |

---

## 📋 Dettaglio Azioni e Sotto-Azioni

### Fase 1: Identificazione Hardware, Rete Dual-Link & Connettività Base (100%)
- [x] **1.1 Identificazione Seriale e Piattaforma**: Identificazione univoca da seriale Apple `C07GD5YKDJD0` (Mac mini Mid 2011, `Macmini5,1`, `A1347`, `MC815LL/A`).
- [x] **1.2 Censimento Hardware Completo**: Intel Core i5-2415M (Sandy Bridge 2C/4T @ 2.3 GHz), 8 GB RAM DDR3 1333 MHz Dual-Channel, SSD Lexar 256 GB SATA III 6 Gb/s nativo.
- [x] **1.3 Validazione OS Linux Headless**: Installazione e validazione Ubuntu Server 24.04 LTS minimal (Kernel `6.8.0-151-generic`).
- [x] **1.4 Generazione e Distribuzione Chiavi SSH**: Creazione chiavi Ed25519 e redazione guida GitHub in [github_key_gen.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/github_key_gen.md) / [github_key_gen.pdf](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/github_key_gen.pdf).
- [x] **1.5 Accesso Diretto SSH da URANO**: Risolto blocco passphrase client, fix conflitto route Tailscale `192.168.1.0/24` su URANO; connessione verificata con chiave `albione_ed25519`.
- [x] **1.6 Automazione Credenziali Privilegiate**: Configurazione file protetto [ALBIONE/.env](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/.env) per esecuzione non presidiata `sudo -S` preservando la password Linux.
- [x] **1.7 Attivazione Driver Wi-Fi Broadcom BCM4331**: Compilazione driver DKMS `bcmwl-kernel-source` (modulo `wl`) su bus PCIe `03:00.0`.
- [x] **1.8 Risoluzione Conflitti Moduli Kernel**: Blacklist permanente `b43`, `bcma`, `ssb`, `brcmsmac` in `/etc/modprobe.d/blacklist-b43-conflict.conf` e autoload `wl` in `/etc/modules-load.d/wl.conf`.
- [x] **1.9 Configurazione Permanente Netplan Dual-Link**:
  * Ethernet `enp2s0f0` (`3c:07:54:0e:d5:cb`): `192.168.1.252` (Metrica 100, Primario).
  * Wi-Fi `wlp3s0` (`28:37:37:14:af:d3`): `192.168.1.203` (Metrica 600, Standby/Failover su `AirTies_Air4960_KY34` 5 GHz).
  * File `/etc/netplan/01-netplan.yaml` protetto (`chmod 600`) con `optional: true` su entrambe le schede.
- [x] **1.10 Collaudo Failover e Reboot a Freddo**: Riavvio forzato senza cavo Ethernet. Riconnessione Wi-Fi autonoma in ~35s, latenza internet $5.6\text{ ms}$, instradamento automatico su metrica 600.
- [x] **1.11 Bonifica Sicurezza Locale**: Eliminazione script temporanei con credenziali da `/home/vixco/` e configurazione profili `~/.ssh/config` (`albione`, `albione-ts`, `albione-eth`, `albione-wifi`).
- [x] **1.12 Integrazione Repository GitHub Dedicato & Distribuzione Chiavi SSH**: Chiave Ed25519 registrata sull'account GitHub **`sunchitacanarama-wq`** (`sunchitacanarama@gmail.com`); verificato endpoint pubblico `https://github.com/sunchitacanarama-wq.keys` e collaudato `ssh-import-id gh:sunchitacanarama-wq` su ALBIONE (`authorized_keys` bonificato). Creato alias SSH `github-albione`, esportati 21 file di configurazione sanitizzati in `system_configs/` (esclusi `.env`, `gmail.txt`, password Wi-Fi, passphrase Borg) ed eseguito push sul repository privato **`sunchitacanarama-wq/albione-server`**.

---

### Fase 2: Gestione Termica Apple SMC & Tuning Headless (100% - Completato)
- [x] **2.1 Ispezione e Installazione Strumenti Termici**: Installati con successo `macfanctld`, `lm-sensors` e `cpufrequtils`. Modulo `applesmc` verificato (38 sensori termici e interfaccia `fan1` operativi).
- [x] **2.2 Calibrazione Soglie Ventola**: Configurato `/etc/macfanctl.conf` con parametri ottimizzati per Mac mini headless (`fan_min: 2000`, `fan_max: 5500`, `temp_avg_floor: 48`, `temp_avg_ceiling: 62`). Demone `macfanctld.service` attivo e reattivo (~1992 RPM a riposo).
- [x] **2.3 Ottimizzazione CPU Governor**: Impostato governor di frequenza CPU `ondemand` permanente su tutti i core logici tramite `/etc/default/cpufrequtils` e `cpufreq-set`.
- [x] **2.4 Tuning del Paging (Swappiness)**: Configurato `vm.swappiness = 10` permanente in `/etc/sysctl.d/99-swappiness.conf` e applicato a runtime per salvaguardare la vita utile dell'SSD Lexar.
- [x] **2.5 Blacklist Moduli Hardware Inutilizzati**: Disattivati moduli non necessari per headless in `/etc/modprobe.d/blacklist-albione-unused.conf` (`bluetooth`, `btusb`, `snd_hda_intel`, `firewire_core`).
- [x] **2.6 Collaudo Termico a Regime**: Temperatura CPU rilevata stabilmente tra $34^\circ\text{C}$ e $38^\circ\text{C}$ a riposo, ampiamente sotto il floor termico di 48°C.

---

### Fase 3: Sottosistema Storage LVM & Mount `/mnt/home` (100% - Completato)
- [x] **3.1 Ispezione Volume Group LVM**: Verificato Volume Group `ubuntu-vg` (235.42 GB totali, 135.42 GB non allocati su `/dev/sda3`).
- [x] **3.2 Creazione Logical Volume Dati**: Creato il volume logico `storage_lv` allocando il 100% dello spazio libero residuo (`135.42g` in `ubuntu-vg`).
- [x] **3.3 Formattazione Filesystem**: Formattazione `ext4` completata con label `ALBIONE_STORAGE` (UUID: `c9733c8f-207e-4b32-9db0-6135f8990632`).
- [x] **3.4 Configurazione Mount Point `/mnt/home`**: Assegnato e montato permanentemente `storage_lv` su `/mnt/home` per ospitare i profili utente ad alta velocità.
- [x] **3.5 Indurimento Boot in `/etc/fstab`**: Registrata configurazione permanente per `/mnt/home` con opzioni di resilienza `defaults,noatime,nofail,x-systemd.device-timeout=5s 0 2`.
- [x] **3.6 Collaudo Mount e TRIM**: Eseguito `mount -a` con esito positivo (133 GB netti disponibili, 126 GB liberi per dati); abilitato `fstrim.timer`. Punto di mount `/mnt/storage` liberato e pronto per il disco dedicato `/dev/sdb` (500 GB).

---

### Fase 3.B: Messa in Sicurezza Archivio Storico macOS (59 GB) da `sdb` a SSD (100% - Completato)
- [x] **3.B.1 Ispezione SMART & Dati `sdb`**: Verificato stato SMART PASSED (0 settori riallocati). Rilevato archivio storico macOS di 59 GB in `/Users/lauravenegoni` (31 GB Foto, 4.8 GB Documenti, 2.4 GB Desktop con cartella Jonas).
- [x] **3.B.2 Creazione Servizio Migrazione Atomico**: Deployato script `/usr/local/bin/migrate_laura_data.sh` e avviato demone `mac-migration.service` via `systemd-run` per copia rsync supervisionata su `/mnt/home/users/laura/mac_archive` e `/mnt/home/users/jonas/mac_archive`.
- [x] **3.B.3 Completamento Copia & Verifica Integrità**: Copia conclusa con successo (`/var/log/mac_migration.done`), verificati 77 GB su `laura/mac_archive` e 1.4 GB su `jonas/mac_archive` con permessi `700`.
- [x] **3.B.4 Formattazione `/dev/sdb` come `/mnt/storage` (500 GB)**: Smontato `/mnt/mac_hd`, rimossa directory, eseguito `wipefs -a /dev/sdb`, creata tabella partizioni GPT (`/dev/sdb1`), formattato ext4 con etichetta `ALBIONE_DATA` (UUID `13a0dabb-1980-440c-aea0-a472396a4281`), configurato montaggio permanente `/etc/fstab` su `/mnt/storage` (435 GB netti liberi) con directory `shared` (SGID `root:albione-family`) e `backups`.

---

### Fase 4: Gestione Utenti, Gruppi e Permessi di Isolamento (100% - Completato)
- [x] **4.1 Creazione Gruppo di Famiglia**: Creato gruppo UNIX comune `albione-family` (GID `1001`).
- [x] **4.2 Assegnazione Amministratore SysAdmin**: Utente `vixco` confermato con pieni privilegi sudo e integrato come membro del gruppo `albione-family`.
- [x] **4.3 Creazione Account Utenti Target**: Creati gli account UNIX personali per `laura`, `vilius`, `jonas` e `sofia` con shell `/bin/bash` e appartenenza ad `albione-family`.
- [x] **4.4 Segregazione Cartelle Private Utenti**: Create `/mnt/storage/users/{laura,vilius,jonas,sofia}` con permessi rigidi `chmod 700` (`rwx------`). Test di isolamento superato (accesso negato tra utenti).
- [x] **4.5 Creazione Directory Condivisa di Famiglia**: Creata `/mnt/storage/shared` con proprietà `root:albione-family` e permessi `chmod 2770` SGID (`rwxrws---`). Ereditarietà gruppo verificata.
- [x] **4.6 Matrice Permessi e Quote Disco**: Redatto il documento formale in [users_and_shares.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/users_and_shares.md) e creati symlink `~/storage` e `~/shared` in ciascuna home directory.

---

### Fase 5: Hardening Sicurezza di Rete, SSH & Firewall UFW (100% - Completato)
- [x] **5.1 Hardening Daemon SSH**: Disabilitata autenticazione a password (`PasswordAuthentication no`) in `/etc/ssh/sshd_config.d/01-albione-hardened.conf` (rimossa direttiva contrastante di `cloud-init`), mantenendo solo chiavi Ed25519 con collaudo di rigetto password riuscito.
- [x] **5.2 Restrizione Accesso Login**: Limitato il login remoto SSH all'unico utente autorizzato (`AllowUsers vixco`), `PermitRootLogin no`, `X11Forwarding no`.
- [x] **5.3 Installazione e Inizializzazione Firewall UFW**: Inizializzato UFW con policy predefinite restrittive (`default deny incoming`, `default allow outgoing`).
- [x] **5.4 Apertura Selettiva Porte di Servizio LAN**: Regole restrittive per porta 22 (SSH), 445/139 (Samba), 137:138/udp (NetBIOS), 9090 (Cockpit), 8080 (Filebrowser), 3000 (Homepage) rigorosamente circoscritte alla sola subnet locale `192.168.1.0/24`.
- [x] **5.5 Regole di Isolamento Assoluto**: Regole di blocco esplicite verso nodi esterni: CRONOS (`100.69.124.19`), MINERVA (`100.99.255.19`), CERBERO (`100.92.243.84`).
- [x] **5.6 Abilitazione e Verifica UFW**: Firewall attivato al boot (`ufw --force enable`) e verificato con `ufw status verbose` (status: active, logging: on).

---

### Fase 6: File Sharing Samba (SMB) Multi-Utente (100% - Completato)
- [x] **6.1 Installazione Stack Samba**: Installati pacchetti `samba` e `smbclient` ufficiali Ubuntu 24.04 LTS (versione Samba `4.19.5-Ubuntu`).
- [x] **6.2 Tuning Globale Samba (`/etc/samba/smb.conf`)**: Configurato protocollo minimo `SMB3`, crittografia SMB supportata, disattivazione spool di stampa e sintassi validata con `testparm`.
- [x] **6.3 Configurazione Share Private Protette**:
  * `[Laura]` -> `/mnt/home/users/laura` (`valid users = laura vixco`, `read only = no`, `create mask = 0700`, `directory mask = 0700`)
  * `[Vilius]` -> `/mnt/home/users/vilius` (`valid users = vilius vixco`, `read only = no`, `create mask = 0700`, `directory mask = 0700`)
  * `[Jonas]` -> `/mnt/home/users/jonas` (`valid users = jonas vixco`, `read only = no`, `create mask = 0700`, `directory mask = 0700`)
  * `[Sofia]` -> `/mnt/home/users/sofia` (`valid users = sofia vixco`, `read only = no`, `create mask = 0700`, `directory mask = 0700`)
- [x] **6.4 Configurazione Share Comune Famiglia**:
  * `[Famiglia]` -> `/mnt/storage/shared` (`valid users = @albione-family`, `read only = no`, `force group = albione-family`, `create mask = 0660`, `directory mask = 2770`)
- [x] **6.5 Assegnazione Password Samba**: Impostate e convalidate credenziali SMB per `vixco`, `laura`, `vilius`, `jonas`, `sofia` in `passdb.tdb`.
- [x] **6.6 Collaudo Connessione e Isolamento Convalidato**: Collaudato con successo da client: `laura` accede regolarmente a `[Laura]` e `[Famiglia]`; tentativo di cross-access su `[Sofia]` rigorosamente respinto con `NT_STATUS_ACCESS_DENIED`. Demoni `smbd` e `nmbd` attivi e abilitati al boot.

---

### Fase 7: Containerizzazione Docker & Cockpit HTML (100% - Completato)
- [x] **7.1 Installazione Docker Engine**: Installato Docker Engine CE ufficiale (versione `29.10.1`) e Docker Compose Plugin (`v5.8.1`). Utente `vixco` inserito nel gruppo `docker`.
- [x] **7.2 Struttura Dati Docker su SSD**: Migrato lo stack da `/mnt/storage/docker` a `/opt/albione-docker/` (SSD interno) per disaccoppiare gli I/O e consentire lo spindown a 15 min dell'HDD USB (`hd-idle`).
- [x] **7.3 Deploy Linux Cockpit**: Installato Cockpit nativo Ubuntu con modulo PCP (`cockpit-pcp`) su porta `9090` con socket systemd attivo (`200 OK`).
- [x] **7.4 Deploy Filebrowser Web**: Avviato container `albione-filebrowser` ("ALBIONE Cloud") su porta `8080` con viste isolate (`Personale/` + `Famiglia/`) e ACL POSIX (`u:vixco:rwX` + `group_add: 1001`).
- [x] **7.5 Deploy Homepage Dashboard**: Avviata dashboard locale `albione-homepage` su porta `3000` aggiornata con collegamenti Tailscale (`100.113.80.34`) + LAN (`192.168.1.202`) e widget risorse solo SSD.
- [x] **7.6 Cap Risorse e Limiti RAM**: Applicati limiti rigidi `mem_limit` nei compose (350 MB per Filebrowser, 250 MB per Homepage). Totale consumo stack: ~120 MB RAM effettivi su 7.7 GB disponibili.
- [x] **7.7 Verifica Healthcheck e Avvio al Boot**: Entrambi i container attivi in stato `healthy` con policy `restart: unless-stopped` e porte operative a livello sistema.
- [x] **7.8 Configurazione Dettagliata Servizi Container**: Creati e collaudati via API login i 5 profili Filebrowser (`vixco` admin scope `/`, `laura`, `vilius`, `jonas`, `sofia` con scope `/<user>` → `Personale/` + `Famiglia/`, lingua IT). Verificato isolamento Linux (`laura` su `sofia` → `Permission denied`).
- [x] **7.9 Sviluppo Cockpit HTML Dedicato per ALBIONE**: Creata la dashboard autonoma [albione_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_cockpit.html) nello stile *Antigravity Cockpit* con selettore IP Tailscale/LAN, probe raggiungibilità live, link diretti (Filebrowser 8080, Cockpit 9090, Homepage 3000) e pulsanti copia-rapida Samba/SSH.
- [x] **7.10 Integrazione Cross-Server nei Cockpit Centrali**: Integrata la vista `🍎 ALBIONE` e la card hardware/energia in [family_server_cockpit.html](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/FAMILY_SERVER/family_server_cockpit.html) previo backup obbligatorio Regola 6 (`family_server_cockpit-last.html` + snapshot `BACKUP/family_server_cockpit-20261206-162433.html`).

---

### Fase 8: Strategia di Backup Cifrato (BorgBackup) (100% - Completato)
- [x] **8.1 Installazione BorgBackup**: Installato Borg nativo su Ubuntu Server 24.04 LTS (versione `borg 1.2.8`).
- [x] **8.2 Inizializzazione Repository Cifrato**: Inizializzato repository su `/mnt/storage/backups/borg-repo` con cifratura `repokey-blake2` e chiave protetta in `/etc/albione_borg_passphrase`.
- [x] **8.3 Sviluppo Script Notturno Automatizzato**: Creato script `/usr/local/bin/albione_backup.sh` per backup atomico di `/mnt/home/users/`, `/mnt/storage/shared/`, `/opt/albione-docker/` ed `/etc/` con compressione veloce `lz4`.
- [x] **8.4 Configurazione Politica di Pruning**: Retention automatica inserita nello script (`--keep-daily=7`, `--keep-weekly=4`, `--keep-monthly=12`).
- [x] **8.5 Schedulazione Timer Systemd**: Attivato e abilitato timer `albione-backup.timer` schedulato alle 03:30 AM ogni notte (`Persistent=true`); verificati 9 archivi giornalieri consecutivi (`2026-11-28` → `2026-12-06`).
- [x] **8.6 Disaster Recovery Dry-Run**: Collaudo ripristino completato dall'archivio `albione_2026-12-06_033016` in `/tmp`: verifica integrità SHA-256 **`MATCH=YES`** su `/etc/hostname` e `/etc/samba/smb.conf`, confermata presenza integrale di `laura/mac_archive` e ripulita cartella temporanea.

---

### Fase 9: Monitoraggio Continuo Locale "Zero-Token" (100% - Completato)
- [x] **9.1 Script Locale di Telemetria**: Sviluppato `/usr/local/bin/albione_health.sh` a costo zero per estrazione autonoma stato dischi, RAM, temperature CPU, ventole SMC e connettività.
- [x] **9.2 Generazione Stato JSON**: Creazione automatica di `/mnt/storage/docker/homepage/config/health.json` integrabile nella dashboard o consultabile da remoto.
- [x] **9.3 Allarmi Locali e Log di Sistema**: Scrittura metrica circolare in `/var/log/albione_health.log` (rotazione automatica a 1000 righe per preservare l'SSD).
- [x] **9.4 Task Scheduler Systemd Timer**: Schedulato `albione-health.timer` per esecuzione ogni 5 minuti a costo zero token senza dipendenze da LLM esterni.

---

### Fase 10: Documentazione Architetturale Completa e Consegna (100% - Completato)
- [x] **10.1 Redazione `albione_architecture.md`**: Specifica tecnica completa di architettura, storage LVM/ext4, rete dual-link e mappatura porte in [albione_architecture.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_architecture.md).
- [x] **10.2 Redazione `albione_setup_guide.md`**: Manuale operativo passo-passo per amministratori (SSH, Samba, Docker, BorgBackup, Healthcheck) in [albione_setup_guide.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_setup_guide.md).
- [x] **10.3 Redazione `users_and_shares.md`**: Registro formale di matrice utenti, percorsi, permessi `0700`/`2770`, share SMB e quote in [users_and_shares.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/users_and_shares.md).
- [x] **10.4 Redazione `services_docker.md`**: Scheda descrittiva di tutti i container Docker, limiti di memoria rigidi per budget 8 GB RAM in [services_docker.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/services_docker.md).
- [x] **10.5 Redazione `albione_backup_plan.md`**: Piano di Disaster Recovery, retention 7/4/12 e istruzioni di ripristino atomico in [albione_backup_plan.md](file:///c:/Users/dario/OneDrive/Documenti/ANTIGRAVITY/ALBIONE/albione_backup_plan.md).
- [x] **10.6 Revisione Finale e Mappe di Progetto**: Allineamento conclusivo del workspace e generazione mappe di sistema aggiornate.

---

*Punch list compilata e registrata in data 22 Novembre 2026. Ripresa dei lavori a partire dalla Fase 2 (Tuning Termico) e Fase 3 (LVM Storage).*
