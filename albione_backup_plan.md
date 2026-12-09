# Piano di Backup e Disaster Recovery (albione_backup_plan.md)

Questo documento definisce l'architettura, la politica di sicurezza crittografica, le finestre di esecuzione e le procedure di ripristino per il server **ALBIONE**.

---

## 1. Principi Architetturali
1. **Isolamento Assoluto**: Il repository di backup risiede su una partizione dedicata del disco interno secondario (`/mnt/storage/backups/borg-repo`) ed è completamente indipendente e isolato dai sistemi di backup di CRONOS, MINERVA e CERBERO.
2. **Cifratura Autonoma**: Algoritmo `repokey-blake2` con passphrase univoca e protetta su filesystem locale in `/etc/albione_borg_passphrase` (`chmod 400`).
3. **Deduplica a Blocchi e Compressione**: Utilizzo della compressione `lz4` che massimizza la velocità di trasferimento e riduce a zero l'impatto termico sulla CPU Intel i5 Sandy Bridge.

---

## 2. Dati Inclusi nel Backup
* **`/mnt/home/users/`**: Tutte le cartelle personali degli utenti (`laura`, `vilius`, `jonas`, `sofia`), inclusi i 78+ GB di archivio storico migrato dal vecchio macOS.
* **`/mnt/storage/shared/`**: Tutti i documenti e media condivisi del gruppo famiglia (`albione-family`).
* **`/etc/`**: Tutte le configurazioni di sistema (Netplan, Samba, UFW, macfanctld, chiavi SSH di host).
* **Esclusioni Intelligenti**:
  * Cache volatili browser (`/mnt/home/*/.cache`)
  * Database temporanei aperti (`filebrowser.db`)

---

## 3. Politica di Retention e Schedulazione
* **Schedulazione**: Ogni notte alle **03:30 AM** tramite systemd timer `albione-backup.timer` con parametro `Persistent=true`.
* **Politica di Pruning Automatico**:
  * **7 archivi giornalieri** (ultimi 7 giorni)
  * **4 archivi settimanali** (ultime 4 settimane)
  * **12 archivi mensili** (ultimi 12 mesi)
* **Compattazione**: Ad ogni ciclo viene invocato `borg compact` per liberare i blocchi eliminati e ottimizzare lo spazio disco su `/mnt/storage`.

---

## 4. Procedure di Disaster Recovery

### Scenario A: Ripristino di un file o cartella cancellata per errore da un utente
```bash
# 1. Posizionarsi in una directory temporanea
cd /tmp

# 2. Esaminare gli archivi disponibili
export BORG_PASSPHRASE=$(sudo cat /etc/albione_borg_passphrase)
sudo -E borg list /mnt/storage/backups/borg-repo

# 3. Estrarre la cartella desiderata dall'archivio scelto (es. albione_2026-11-28_112850)
sudo -E borg extract /mnt/storage/backups/borg-repo::albione_2026-11-28_112850 mnt/home/users/laura/Documents

# 4. Spostare i file ripristinati al percorso originale correggendo i permessi
sudo rsync -av /tmp/mnt/home/users/laura/Documents/ /mnt/home/users/laura/Documents/
sudo chown -R laura:laura /mnt/home/users/laura/Documents
```

### Scenario B: Ripristino Completo del Sistema dopo Guasto SSD
Se l'SSD primario dovesse guastarsi, l'intero archivio dati e le configurazioni storiche rimangono intatti sull'HDD secondario (`/dev/sdb1`). Dopo aver sostituito l'SSD e reinstallato Ubuntu Server base:
1. Montare l'HDD secondario su `/mnt/storage`.
2. Ripristinare `/mnt/home/users` e `/etc` direttamente dal repository `/mnt/storage/backups/borg-repo` con il comando `borg extract`.
3. In meno di 30 minuti l'intero server e tutti i file della famiglia tornano operativi.
