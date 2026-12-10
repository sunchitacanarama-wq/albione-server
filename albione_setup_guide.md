# Guida Operativa di Configurazione e Manutenzione ALBIONE (albione_setup_guide.md)

Questa guida raccoglie tutte le istruzioni operative e i comandi necessari per la gestione e manutenzione del server headless **ALBIONE**.

---

## 1. Connessione e Accesso Amministrativo (SSH)

L'accesso SSH è consentito **esclusivamente** tramite chiave crittografica `albione_ed25519` con l'utente `vixco`.

```powershell
# Da URANO via LAN Ethernet:
ssh vixco@192.168.1.252

# Da URANO via Wi-Fi:
ssh vixco@192.168.1.203

# Da qualsiasi postazione via Tailscale:
ssh albione
# oppure:
ssh vixco@100.113.80.34
```

---

## 2. Gestione File Sharing Samba (SMB)

### Aggiunta o Modifica Password Utente SMB:
```bash
sudo smbpasswd -a <nome_utente>
sudo smbpasswd -e <nome_utente>
```

### Verifica Stato e Sintassi Samba:
```bash
sudo testparm -s
sudo systemctl status smbd nmbd
```

### Accesso Client:
* **Windows**: `\\192.168.1.252` oppure `\\100.113.80.34`
* **macOS (Finder)**: `smb://192.168.1.252` oppure `smb://100.113.80.34`

---

## 3. Gestione Container Docker (Filebrowser & Homepage)

I file di configurazione e i volumi dello stack risiedono in `/mnt/storage/docker/`.

```bash
cd /mnt/storage/docker

# Verificare lo stato dei container e l'uso delle risorse:
docker ps
docker stats --no-stream

# Riavviare lo stack:
docker compose restart

# Arrestare e riavviare con nuove immagini:
docker compose down
docker compose up -d
```

---

## 4. Gestione Backup Notturno Cifrato (BorgBackup)

Il backup è schedulato automaticamente ogni notte alle **03:30 AM**.

```bash
# Eseguire un backup manuale immediato:
sudo systemctl start albione-backup.service

# Leggere i log del backup:
sudo tail -f /var/log/albione_backup.log

# Elencare gli archivi presenti nel repository cifrato:
sudo bash -c "export BORG_PASSPHRASE=\$(cat /etc/albione_borg_passphrase); borg list /mnt/storage/backups/borg-repo"

# Ripristinare un file o una directory da un archivio:
cd /tmp
sudo bash -c "export BORG_PASSPHRASE=\$(cat /etc/albione_borg_passphrase); borg extract /mnt/storage/backups/borg-repo::<nome_archivio> mnt/home/users/laura/<percorso_file>"
```

---

## 5. Controllo Stato Salute "Zero-Token"

Lo script locale raccoglie lo stato ogni 5 minuti senza consumare token:

```bash
# Esecuzione manuale dell'healthcheck:
sudo /usr/local/bin/albione_health.sh

# Lettura log di telemetria locale:
tail -n 20 /var/log/albione_health.log

# Ispezione JSON esportato per la dashboard:
cat /opt/albione-docker/homepage/config/health.json
```

---

## 6. Gestione Regolabile Spindown Dischi Meccanici Esterni (`albione-spindown`)

Tutti i dischi meccanici esterni (`ROTA=1`, attualmente `/dev/sdb` Hitachi 500 GB e `/dev/sdc` WD 1 TB) vengono gestiti automaticamente da **`albione-spindown`** (`/usr/local/bin/albione_spindown.sh`), che sincronizza `/etc/albione_spindown.conf`, `hd-idle` e `/etc/hdparm.conf` escludendo sempre l'SSD di sistema (`sda`):

```bash
# Verificare timeout attivo, PID reale hd-idle, file aperti su /mnt/storage e ultimi eventi
sudo albione-spindown status

# Regolare il tempo di spegnimento in minuti (default: 15 | es. 10, 15, 20, 30, 60)
sudo albione-spindown set 15
sudo albione-spindown set 30

# Disabilitare temporaneamente lo spindown (es. durante grandi copie/manutenzioni)
sudo albione-spindown off

# Forzare subito lo standby su tutti i dischi meccanici (o su un disco singolo)
sudo albione-spindown now all
sudo albione-spindown now sdb
```
