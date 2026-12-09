# Architettura di Sistema - Server ALBIONE (albione_architecture.md)

| Componente | Valore / Specifica | Note Operative |
| :--- | :--- | :--- |
| **Hardware** | Apple Mac mini Mid 2011 (`Macmini5,1` / `A1347`) | Serial Number: `C07GD5YKDJD0` |
| **Processore** | Intel Core i5-2415M (Sandy Bridge, 2C/4T @ 2.30 GHz) | Governor: `ondemand`, TDP ottimizzato |
| **Memoria RAM** | 8 GB DDR3 1333 MHz Dual-Channel | Swappiness: `vm.swappiness = 10` |
| **Storage 1 (SSD)** | Lexar 256 GB SATA III 6 Gb/s | `/` (Ubuntu 100GB) + `/mnt/home` (LVM 135GB) |
| **Storage 2 (HDD)** | Hitachi 500 GB SATA 3 Gb/s (`HTS547550A9E384`) | `/mnt/storage` (ext4 `ALBIONE_DATA`, 435GB liberi) |
| **Sistema Operativo** | Ubuntu Server 24.04.1 LTS Minimal | Kernel `6.8.0-151-generic` |
| **Rete Primaria** | Gigabit Ethernet Broadcom BCM57765 (`enp2s0f0`) | `192.168.1.252` (Metrica 100) |
| **Rete Standby** | Wi-Fi Broadcom BCM4331 (`wlp3s0`) | `192.168.1.203` (Metrica 600, failover 35s) |
| **VPN Remota** | Tailscale (`tailscale0`) | IP: `100.113.80.34` (Account: `sunchitacanarama`) |

---

## 1. Topologia Storage e Isolamento Dati

```
SSD LEXAR 256GB (/dev/sda)
├── sda1 (1 GB FAT32)       -> /boot/efi
├── sda2 (2 GB ext4)        -> /boot
└── sda3 (235.4 GB LVM ubuntu-vg)
    ├── ubuntu--lv (100 GB) -> / (Root OS, log, binari)
    └── storage_lv (135.4 GB)-> /mnt/home (SSD veloce per utenti)
        ├── users/laura     (chmod 700, laura:laura - Archivio 77 GB)
        ├── users/vilius    (chmod 700, vilius:vilius)
        ├── users/jonas     (chmod 700, jonas:jonas - Archivio 1.4 GB)
        └── users/sofia     (chmod 700, sofia:sofia)

HDD HITACHI 500GB USB (/dev/sdb) — Spindown automatico 15 min (hd-idle)
└── sdb1 (465.8 GB ext4)    -> /mnt/storage (Archivio di massa & Backup a riposo)
    ├── shared/             (chmod 2770, root:albione-family)
    └── backups/            (chmod 750, root:root - BorgBackup repo)

SSD RUNTIME DOCKER (/opt/albione-docker su /)
├── docker-compose.yml      (disaccoppiato da HDD per consentire spindown)
├── filebrowser/            (filebrowser.db + settings.json su SSD)
└── homepage/config/        (YAML + health.json scritto ogni 5 min su SSD)
```

---

## 2. Matrice Servizi e Mappatura Porte

| Porta | Protocollo | Servizio | Destinazione / Percorso | Permessi / Accesso |
| :---: | :---: | :--- | :--- | :--- |
| **`22`** | TCP | SSH (OpenSSH Server) | Amministrazione remota | Solo chiavi Ed25519, `AllowUsers vixco` |
| **`445, 139`** | TCP | Samba SMB3 File Sharing | `[Famiglia]`, `[Laura]`, `[Vilius]`, `[Jonas]`, `[Sofia]` | Isolamento `0700` privato, `2770` comune |
| **`8080`** | TCP | Filebrowser Web UI | Mount `/mnt/home/users` e `/mnt/storage/shared` | Container Docker, max 350 MB RAM |
| **`9090`** | TCP | Cockpit Web Console | Performance Co-Pilot (PCP) e telemetria hardware | Nativo Ubuntu, monitoraggio hardware Apple |
| **`3000`** | TCP | Homepage Dashboard | Cruscotto visivo integrato | Container Docker, max 250 MB RAM |
| **VPN** | UDP | Tailscale (`tailscale0`) | IP `100.113.80.34` | Whitelist UFW, isolamento da CRONOS/MINERVA |

---

## 3. Strategia di Sicurezza e Ridondanza
* **Isolamento di Rete**: Regole esplicite di blocco (UFW DENY OUT) verso `100.69.124.19` (CRONOS), `100.99.255.19` (MINERVA) e `100.92.243.84` (CERBERO).
* **Backup Cifrato Borg**: Repository autonomo `/mnt/storage/backups/borg-repo` con algoritmo `repokey-blake2`, timer automatico notturno alle 03:30 AM (`albione-backup.timer`).
* **Telemetria Zero-Token**: Healthcheck locale ogni 5 minuti (`albione-health.timer`) con logging circolare e stato esportato in JSON per la dashboard.
