# Matrice Utenti, Permessi e Condivisioni: Server ALBIONE

| Documento | Versione | Data Aggiornamento | Stato |
| :--- | :--- | :--- | :--- |
| `users_and_shares.md` | 1.0.0 | 2026-11-22 | Configurato e Collaudato con Successo |

---

## 1. Struttura Utenti e Gruppi di Sistema

Il server ALBIONE è configurato secondo una rigida politica di isolamento dei dati privati, garantendo al contempo un'area di condivisione comune per la famiglia.

### Matrice Utenti e Privilegi

| Utente | Ruolo | UID / GID | Gruppo Primario | Gruppi Secondari | Home Directory | Storage Privato | Shell |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`vixco`** | **Amministratore (SysAdmin)** | `1000` / `1000` | `vixco` | `sudo`, `adm`, `albione-family`, `cdrom`, `dip`, `plugdev`, `lxd` | `/home/vixco` | `/home/vixco` | `/bin/bash` |
| **`laura`** | Membro Famiglia | `1001` / `1002` | `laura` | `albione-family` | `/home/laura` | `/mnt/home/users/laura` | `/bin/bash` |
| **`vilius`** | Membro Famiglia | `1002` / `1003` | `vilius` | `albione-family` | `/home/vilius` | `/mnt/home/users/vilius` | `/bin/bash` |
| **`jonas`** | Membro Famiglia | `1003` / `1004` | `jonas` | `albione-family` | `/home/jonas` | `/mnt/home/users/jonas` | `/bin/bash` |
| **`sofia`** | Membro Famiglia | `1004` / `1005` | `sofia` | `albione-family` | `/home/sofia` | `/mnt/home/users/sofia` | `/bin/bash` |

*Gruppo Comune di Famiglia*: `albione-family` (GID `1001`)

---

## 2. Matrice Cartelle e Permessi di Isolamento

L'architettura dello storage è organizzata su due livelli distinti:
1. **`/mnt/home` (Volume LVM `storage_lv` su SSD Lexar da 135.4 GB)**: ospita le cartelle private degli utenti (`/mnt/home/users/*`) e la condivisione iniziale di famiglia (`/mnt/home/shared`), con altissima reattività di I/O.
2. **`/mnt/storage` (Disco HDD Hitachi 500 GB `/dev/sdb`)**: dedicato all'archiviazione massiva, media e backup di famiglia.

| Percorso Directory | Proprietario | Gruppo | Permessi Ottali | Diritti Simbolici | Descrizione e Vincoli di Accesso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/mnt/home/shared` | `root` | `albione-family` | **`2770`** | `rwxrws---` | **Area comune di famiglia**: accessibile a tutti i membri di `albione-family`. Il bit **SGID (2)** assicura che qualsiasi file o cartella creata all'interno erediti automaticamente il gruppo `albione-family`. |
| `/mnt/home/users/laura` | `laura` | `laura` | **`0700`** | `rwx------` | **Cartella privata Laura**: accesso esclusivo. Bloccata a qualsiasi altro utente. |
| `/mnt/home/users/vilius` | `vilius` | `vilius` | **`0700`** | `rwx------` | **Cartella privata Vilius**: accesso esclusivo. Bloccata a qualsiasi altro utente. |
| `/mnt/home/users/jonas` | `jonas` | `jonas` | **`0700`** | `rwx------` | **Cartella privata Jonas**: accesso esclusivo. Bloccata a qualsiasi altro utente. |
| `/mnt/home/users/sofia` | `sofia` | `sofia` | **`0700`** | `rwx------` | **Cartella privata Sofia**: accesso esclusivo. Bloccata a qualsiasi altro utente. |

### Collegamenti Simbolici (Symlink) per Comodità
In ciascuna home directory degli utenti (`/home/<utente>/`) sono stati configurati i collegamenti simbolici:
- `~/storage` $\rightarrow$ `/mnt/home/users/<utente>`
- `~/shared` $\rightarrow$ `/mnt/home/shared`

Anche per l'amministratore `vixco` è presente il symlink `~/shared` $\rightarrow$ `/mnt/home/shared`.

---

## 3. Credenziali Iniziali e Gestione Password

| Utente | Password Iniziale UNIX | Password Samba SMB (In Predisposizione) |
| :--- | :--- | :--- |
| **`vixco`** | *[Custodita in ALBIONE/.env]* | *[Custodita in ALBIONE/.env]* |
| **`laura`** | `laura2026` | `laura2026` |
| **`vilius`** | `vilius2026` | `vilius2026` |
| **`jonas`** | `jonas2026` | `jonas2026` |
| **`sofia`** | `sofia2026` | `sofia2026` |

> [!NOTE]
> Gli utenti o l'amministratore possono aggiornare in qualsiasi momento la password UNIX tramite il comando `passwd <utente>` e la password Samba tramite `smbpasswd <utente>`.

---

## 4. Integrazione con Futuro Disco di Storage Esterno/Dedicato

È pianificato l'inserimento di un disco di archiviazione dedicato successivo. Grazie all'architettura con mount point `/mnt/storage` e all'uso di opzioni `nofail` in `/etc/fstab`, il passaggio avverrà in totale trasparenza:

1. **All'inserimento del disco storage dedicato**:
   - Verrà formattato in `ext4` (o montato se già formattato).
   - Verrà associato a `/mnt/storage` tramite il suo UUID univoco in `/etc/fstab`.
   - L'intera struttura delle directory (`users/` e `shared/`) e i relativi permessi `0700`/`2770` rimarranno identici, garantendo zero impatto sulle configurazioni utente e sulle share di rete.
2. **Riutilizzo del volume LVM interno (`storage_lv`)**:
   - I ~135 GB dell'SSD Lexar interno rimarranno a disposizione per i volumi Docker, database e caching di sistema ad alta velocità.
