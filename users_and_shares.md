# Matrice Utenti, Permessi e Servizi: Server ALBIONE

| Documento | Versione | Data Aggiornamento | Stato |
| :--- | :--- | :--- | :--- |
| `users_and_shares.md` | 2.0.0 | 2026-12-10 | Produzione — Collaudato 25/25 Live |

---

## 1. Struttura Utenti e Gruppi di Sistema (Ubuntu 24.04 LTS)

Il server **ALBIONE** applica una politica rigorosa di isolamento dei dati privati combinata con aree di collaborazione familiare (`albione-family`, GID `1001`) e separazione netta tra servizi utente e servizi di amministrazione infrastrutturale.

### Matrice Utenti UNIX

| Utente | Ruolo | UID / GID | Gruppo Primario | Gruppi Secondari | Home Directory | Storage Privato (SSD) | Shell |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`vixco`** | **Amministratore (SysAdmin)** | `1000` / `1000` | `vixco` | `sudo`, `docker`, `adm`, `albione-family`, `cdrom`, `dip`, `plugdev`, `lxd` | `/home/vixco` | `/home/vixco` | `/bin/bash` |
| **`laura`** | Membro Famiglia | `1001` / `1002` | `laura` | `albione-family` | `/home/laura` | `/mnt/home/users/laura` | `/bin/bash` |
| **`vilius`** | Membro Famiglia | `1002` / `1003` | `vilius` | `albione-family` | `/home/vilius` | `/mnt/home/users/vilius` | `/bin/bash` |
| **`jonas`** | Membro Famiglia | `1003` / `1004` | `jonas` | `albione-family` | `/home/jonas` | `/mnt/home/users/jonas` | `/bin/bash` |
| **`sofia`** | Membro Famiglia | `1004` / `1005` | `sofia` | `albione-family` | `/home/sofia` | `/mnt/home/users/sofia` | `/bin/bash` |

*Gruppo Comune di Famiglia*: `albione-family` (GID `1001`).

---

## 2. Matrice Completa Accessi Multi-Servizio (5×5 Verificata Live)

Tutti i 5 profili sono stati creati, configurati e collaudati con autenticazione live (`25/25 OK` il 10/12/2026):

| Utente | Ubuntu UNIX | Samba SMB3 (`:445`) | Filebrowser (`:8080`) | Nextcloud 34 (`:8082`) | Paperless-ngx (`:8010`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`vixco`** | Admin (`sudo`, `docker`, SSH Ed25519) | `[Famiglia]` + admin su tutte le share | **Admin** (scope `/`) | **Admin** (illimitato) | **Superuser / Admin** |
| **`laura`** | Standard (`albione-family`) | `[Laura]` + `[Famiglia]` | Utente (`Personale/` + `Famiglia/`) | Utente (`albione-family`, quota **100 GB**) | Utente (`albione-family`, 44 permessi doc) |
| **`vilius`** | Standard (`albione-family`) | `[Vilius]` + `[Famiglia]` | Utente (`Personale/` + `Famiglia/`) | Utente (`albione-family`, quota **100 GB**) | Utente (`albione-family`, 44 permessi doc) |
| **`jonas`** | Standard (`albione-family`) | `[Jonas]` + `[Famiglia]` | Utente (`Personale/` + `Famiglia/`) | Utente (`albione-family`, quota **100 GB**) | Utente (`albione-family`, 44 permessi doc) |
| **`sofia`** | Standard (`albione-family`) | `[Sofia]` + `[Famiglia]` | Utente (`Personale/` + `Famiglia/`) | Utente (`albione-family`, quota **100 GB**) | Utente (`albione-family`, 44 permessi doc) |

### Dettagli Permessi per Servizio Applicativo
* **Filebrowser (`http://100.113.80.34:8080` — *"ALBIONE Cloud"*)**:
  * Ogni membro della famiglia ha uno scope confinato alla propria vista virtuale (`/<utente>/Personale` + `/<utente>/Famiglia`).
  * Il container opera come UID `1000` (`vixco`) con `group_add: 1001` e ACL POSIX (`u:vixco:rwX`) sulle cartelle private: nessun utente può navigare nelle directory altrui.
* **Nextcloud 34 (`http://100.113.80.34:8082`)**:
  * Tutti i 4 familiari appartengono al gruppo `albione-family` con quota storage impostata a **100 GB** ciascuno sull'HDD `/mnt/storage/nextcloud/data`.
  * Policy password allineata (`minLength=8`, `enforceHaveIBeenPwned=0`). Autenticazione WebDAV verificata (`HTTP 207 Multi-Status`).
* **Paperless-ngx (`http://100.113.80.34:8010`)**:
  * Gruppo Django `albione-family` configurato con **44 permessi applicativi** (creazione, visualizzazione, modifica e gestione di documenti, tag, corrispondenti, tipi documento, percorsi archiviazione, note, viste salvate e campi personalizzati; `is_staff=False`, `is_superuser=False`).
  * Autenticazione API Token (`/api/token/`) verificata live per tutti i 5 account.

### Servizi Infrastrutturali Riservati al Solo Amministratore (`vixco`)
Per sicurezza operativa i seguenti servizi **non** prevedono account per i membri della famiglia:
* **SSH / SFTP (`:22`)** — `AllowUsers vixco`, sole chiavi Ed25519 (`PasswordAuthentication no`).
* **Linux Cockpit (`:9090` HTTPS)** — amministrazione sistema Ubuntu, dischi e systemd.
* **ALBIONE Control (`:8099`)** — accensione/spegnimento stack Docker e regolazione spindown HDD (HTTP Basic `vixco`).
* **Portainer CE (`:9443` HTTPS)** — gestione container/stack Docker.
* **Uptime Kuma (`:3001`)** — monitoraggio uptime e alert.
* **Syncthing (`:8384`)** — gestione nodi sync P2P.

*(Nota: **Homepage `:3000`** è una dashboard di sola navigazione accessibile in LAN/Tailscale senza login, che rimanda ai singoli servizi protetti.)*

---

## 3. Matrice Cartelle, Storage & Permessi di Isolamento

Architettura storage disaccoppiata (SSD per OS/DB/home, HDD USB per archivio massivo con spindown regolabile a 15 min):
1. **`/mnt/home` (Volume LVM `storage_lv` su SSD Lexar 256 GB — 133 GB netti)**: cartelle private utenti (`/mnt/home/users/*`, inclusi archivi macOS migrati `laura` 77 GB e `jonas` 1.4 GB).
2. **`/mnt/storage` (HDD Hitachi 500 GB USB `/dev/sdb1`, `ALBIONE_DATA` — 458 GB netti)**: cartella condivisa `shared/`, archivi `nextcloud/data/`, `paperless/{media,consume,export}`, `syncthing/` e `backups/borg-repo`.

| Percorso Directory | Proprietario | Gruppo | Permessi Ottali | ACL POSIX | Descrizione e Vincoli di Accesso |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `/mnt/storage/shared` | `root` | `albione-family` | **`2770`** | `u:vixco:rwX` | **Area comune di famiglia** (`[Famiglia]` Samba & `Famiglia/` Filebrowser). Il bit SGID (`2`) propaga automaticamente il gruppo `albione-family`. |
| `/mnt/home/users/laura` | `laura` | `laura` | **`0700`** | `u:vixco:rwX` | **Cartella privata Laura** (`[Laura]` Samba & `Personale/` Filebrowser). Isolata da tutti gli altri familiari. |
| `/mnt/home/users/vilius` | `vilius` | `vilius` | **`0700`** | `u:vixco:rwX` | **Cartella privata Vilius** (`[Vilius]` Samba & `Personale/` Filebrowser). Isolata da tutti gli altri familiari. |
| `/mnt/home/users/jonas` | `jonas` | `jonas` | **`0700`** | `u:vixco:rwX` | **Cartella privata Jonas** (`[Jonas]` Samba & `Personale/` Filebrowser). Isolata da tutti gli altri familiari. |
| `/mnt/home/users/sofia` | `sofia` | `sofia` | **`0700`** | `u:vixco:rwX` | **Cartella privata Sofia** (`[Sofia]` Samba & `Personale/` Filebrowser). Isolata da tutti gli altri familiari. |

* **Isolamento Cross-User Collaudato**: sia su Linux (`Permission denied`) sia su Samba SMB3 (`NT_STATUS_ACCESS_DENIED`) nessun familiare può accedere alle cartelle altrui.
* **Symlink Comodi nelle Home UNIX**: `/home/<utente>/storage` → `/mnt/home/users/<utente>` e `/home/<utente>/shared` → `/mnt/storage/shared`.

---

## 4. Credenziali Iniziali e Comandi Gestione Password

| Utente | Password Iniziale (Ubuntu, Samba, Filebrowser, Nextcloud, Paperless) | Nota Sicurezza |
| :--- | :--- | :--- |
| **`vixco`** | *[Custodita in `ALBIONE/.env`]* | Password amministrativa esclusa da Git; SSH solo Ed25519. |
| **`laura`** | `laura2026` | Consigliato cambio password al primo accesso Web (Nextcloud / Filebrowser / Paperless). |
| **`vilius`** | `vilius2026` | Consigliato cambio password al primo accesso Web (Nextcloud / Filebrowser / Paperless). |
| **`jonas`** | `jonas2026` | Consigliato cambio password al primo accesso Web (Nextcloud / Filebrowser / Paperless). |
| **`sofia`** | `sofia2026` | Consigliato cambio password al primo accesso Web (Nextcloud / Filebrowser / Paperless). |

### Comandi Rapidi di Manutenzione Utenti (su ALBIONE)
```bash
# Cambio password UNIX e Samba SMB3
sudo passwd <utente>
sudo smbpasswd <utente>

# Gestione utenti e quote Nextcloud
docker exec -u www-data albione-nextcloud-app php occ user:list
docker exec -u www-data albione-nextcloud-app php occ user:resetpassword <utente>
docker exec -u www-data albione-nextcloud-app php occ user:setting <utente> files quota "100 GB"

# Cambio password utente Paperless-ngx
docker exec -it albione-paperless-web python3 manage.py changepassword <utente>

# Cambio password utente Filebrowser (via UI admin :8080 -> Impostazioni -> Gestione Utenti)
```
