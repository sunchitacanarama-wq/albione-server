# Registro Hardware e Specifiche di Rete: Server ALBIONE

| Documento | Versione | Data Aggiornamento | Stato |
| :--- | :--- | :--- | :--- |
| `hw_albione.md` | 1.1.0 | 2026-11-22 | Identificazione Seriale Verificata |

---

## 1. Identificazione Esatta della Macchina

- **Numero di Serie**: `C07GD5YKDJD0` (Formato 12 caratteri Apple; codifica `DJD0`)
- **Modello Commerciale**: **Apple Mac mini (Mid 2011)**
- **Model Identifier**: `Macmini5,1`
- **Model Number**: `A1347`
- **Codice Ordine Apple**: `MC815LL/A`
- **Sito di Produzione**: Quanta Computer (Changshu, Cina - identificativo `C07`)
- **Periodo di Fabbricazione**: Seconda metà 2011 (Settimana ~39, Ottobre 2011)
- **Fattore di Forma**: Unibody compatto in alluminio ($19.7 \times 19.7 \times 3.6\text{ cm}$) senza lettore ottico
- **Alimentazione**: Integrata interna $85\text{W}$ ($100\text{--}240\text{V AC}, 50\text{--}60\text{ Hz}$)
- **Consumi Reali**: $\sim 9\text{W} - 12\text{W}$ in idle headless; picco massimo $\sim 45\text{W}$

---

## 2. Specifiche CPU, Grafica e Risorse di Calcolo

### Processore (CPU)
- **Modello**: Intel Core i5-2415M (Architettura *Sandy Bridge*, 32nm)
- **Frequenza Base**: $2.30\text{ GHz}$
- **Turbo Boost**: Fino a $2.90\text{ GHz}$
- **Core / Thread**: 2 Core fisici / 4 Thread logici (Hyper-Threading)
- **Cache L3**: $3\text{ MB}$ Intel Smart Cache
- **TDP**: $35\text{W}$
- **Istruzioni & Virtualizzazione**: x86_64, Intel VT-x (abilitata), AES-NI (accelerazione crittografica per BorgBackup e SSH)
- **Governor Linux Raccomandato**: `ondemand` per massimizzare il risparmio energetico e abbattere le temperature a riposo.

### Chipset Grafico
- **GPU**: Intel HD Graphics 3000 (integrata nel die CPU Sandy Bridge)
- **Driver Linux**: `i915` (modalità headless con disattivazione buffer video per risparmiare memoria)

---

## 3. Memoria RAM (8 GB Installati)

- **Capacità**: $8\text{ GB}$ ($8192\text{ MB}$)
- **Tipologia**: DDR3 SO-DIMM a $1333\text{ MHz}$ (PC3-10600)
- **Layout Moduli**: 2x Slot SODIMM da $4\text{ GB}$ (Dual-Channel attivo)
- **Espandibilità Massima Piattaforma**: Fino a $16\text{ GB}$ (2x 8GB DDR3 1333/1600 MHz)

### Ripartizione e Budget RAM Headless (8 GB)

```
+-----------------------------------------------------------------------------------------------+
|                                      RAM TOTALE (8 GB)                                        |
+---------------------+----------------------------+--------------------------------------------+
|  OS & Demoni Base   | Servizi, Samba & Docker    |       Buffer / Pagecache & Headroom        |
|    ~300 - 350 MB    |        ~600 - 900 MB       |               ~6.8 - 7.1 GB                |
+---------------------+----------------------------+--------------------------------------------+
```

| Componente | Consumo Stimato | Ruolo nel Sistema |
| :--- | :--- | :--- |
| **Kernel Linux 6.8 + Systemd** | ~280 – 320 MB | Gestione hardware, I/O e stack di rete |
| **Demoni (`macfanctld`, UFW, SSH)** | ~50 MB | Sicurezza perimetrale e controllo ventola Apple SMC |
| **Samba SMB (Laura, Vilius, Jonas, Sofia)** | ~180 – 250 MB | Condivisioni private protette `0700` e cartella `albione-family` |
| **Cockpit Project Web Console** | ~60 MB | Gestione dischi e aggiornamenti (on-demand) |
| **Filebrowser (Go Native)** | ~35 MB | File manager web leggero |
| **Homepage Dashboard** | ~110 MB | Dashboard di navigazione locale |
| **Eventuale Nextcloud / Docker Extra** | ~400 – 600 MB | Ampiamente sostenibile senza rischio OOM |
| **RAM Libera / Buffer Cache** | **~6.5 – 6.8 GB** | **Saturazione Gigabit LAN ($112\text{ MB/s}$)** con scritture in RAM |

### Paginazione Kernel
```ini
# /etc/sysctl.d/99-swappiness.conf
vm.swappiness = 10
```

---

## 4. Sottosistema Storage (SSD Lexar 256 GB)

- **Unità Disco**: SSD Lexar 2.5" SATA III
- **Capacità**: $256\text{ GB}$ (effettivi formattati: $\sim 238\text{ GiB}$)
- **Interfaccia Macmini5,1**: **SATA III ($6.0\text{ Gb/s}$)** — la scheda madre supporta la piena velocità SATA III nativa a $6\text{ Gb/s}$
- **Throughput Rilevabile**: Fino a $520\text{ MB/s}$ lettura sequenziale, $450\text{ MB/s}$ scrittura
- **Supporto TRIM**: Attivo tramite `fstrim.timer`

### Layout Partizioni Effettivo su `/dev/sda` (SSD Lexar 256 GB)

| Partizione | Dimensione | Filesystem / Tipo | Mount Point | Scopo |
| :--- | :--- | :--- | :--- | :--- |
| `/dev/sda1` | $1.0\text{ GB}$ | FAT32 | `/boot/efi` | Partizione EFI Bootloader (GRUB x86_64-efi) |
| `/dev/sda2` | $2.0\text{ GB}$ | ext4 | `/boot` | Kernel Linux e immagini initramfs |
| `/dev/sda3` | $235.4\text{ GB}$ | LVM2 (PV in `ubuntu-vg`) | - | Volume Group LVM principale del sistema |
| `ubuntu-vg/ubuntu-lv` | $100.0\text{ GB}$ | ext4 | `/` | Root filesystem OS, log e runtime Docker |
| *Spazio LVM Libero* | $\sim 135.4\text{ GB}$ | Non allocato | - | Pronto per creazione `storage_lv` su `/mnt/storage` |

---

## 5. Porte I/O Fisiche e Connettività

```
[ RETRO MAC MINI 2011 (A1347 - Macmini5,1) ]
----------------------------------------------------------------------------------
[ Power ] [ RJ-45 LAN ] [ FireWire 800 ] [ HDMI ] [ Thunderbolt 1 ] [ 4x USB 2.0 ] [ SDXC ]
----------------------------------------------------------------------------------
```

- **Ethernet (Primaria)**: Broadcom BCM57765 Gigabit PCI-E (`10/100/1000BASE-T`)
  - Interfaccia logica: `enp2s0f0`
  - MAC Address rilevato: `3c:07:54:0e:d5:cb`
  - Indirizzo IP: `192.168.1.252` (Metric 100)
  - Driver kernel attivo: `tg3`
- **Wi-Fi Integrato (Secondaria / Wireless)**: Broadcom BCM4331 802.11a/b/g/n (`14e4:4331`, rev 02) su bus PCI `03:00.0`
  - Interfaccia logica: `wlp3s0`
  - MAC Address: `28:37:37:14:af:d3`
  - Indirizzo IP: `192.168.1.203` (Metric 600)
  - Rete Associata: `AirTies_Air4960_KY34` (Banda 5 GHz / 5.28 GHz, AP `A0:2D:13:48:B2:CC`)
  - Driver kernel attivo: `wl` (Broadcom 802.11 Linux STA)
- **Kernel Attivo a Runtime**: Linux 6.8.0-151-generic (Ubuntu 24.04 LTS x86_64)
- **Thunderbolt**: 1x Thunderbolt 1 ($10\text{ Gbps}$, utilizzabile con adattatori o storage esterno ad alta velocità).
- **FireWire**: 1x FireWire 800 ($800\text{ Mbps}$).
- **Video**: 1x HDMI 1.4 + 1x Thunderbolt (Mini DisplayPort).
- **Audio**: 1x Ingresso minijack $3.5\text{ mm}$ + 1x Uscita cuffie/ottica $3.5\text{ mm}$.
- **SD Card**: 1x Slot SDXC integrato (connesso su bus PCIe).

### Gestione Moduli Kernel e Risoluzione Conflitti Wi-Fi

Per consentire il funzionamento stabile del Wi-Fi Broadcom BCM4331 con il driver proprietario `wl` (`bcmwl-kernel-source`), è stato necessario disattivare il modulo open source `b43` e i moduli associati che andavano in conflitto sul bus PCIe `03:00.0`:

```bash
# /etc/modprobe.d/blacklist-b43-conflict.conf
blacklist b43
blacklist bcma
blacklist ssb
blacklist brcmsmac
```

Il modulo `wl` è caricato automaticamente all'avvio:
```bash
# /etc/modules-load.d/wl.conf
wl
```

Altri moduli non necessari per un server headless (Bluetooth, audio, FireWire) possono essere disabilitati per risparmio energetico:
```bash
# /etc/modprobe.d/blacklist-albione-unused.conf
blacklist btusb
blacklist bluetooth
blacklist snd_hda_intel
blacklist firewire_core
```

---

## 6. Gestione Termica Apple SMC (`macfanctld`)

- **Chip SMC**: Apple System Management Controller proprietario
- **Raffreddamento**: Ventola centrifuga singola ad alta efficienza
- **Demone**: `macfanctld`
- **Configurazione Consigliata** (`/etc/macfanctl.conf`):
  ```ini
  fan_min: 2000
  fan_max: 5500
  temp_avg_floor: 48
  temp_avg_ceiling: 62
  ```
- **Range Termico Obiettivo**: $48^\circ\text{C} - 55^\circ\text{C}$ a riposo, $< 70^\circ\text{C}$ a pieno carico.

---

## 7. Architettura di Rete Dual-Link e Regole di Isolamento

### Matrice Interfacce di Rete (Dual-Link con Failover)

ALBIONE è dotato di due canali di connessione indipendenti con priorità automatica gestita via metrica di routing IP:

| Canale | Interfaccia | MAC Address | IP Assegnato | Metrica | Stato / Ruolo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ethernet (Primaria)** | `enp2s0f0` | `3c:07:54:0e:d5:cb` | `192.168.1.252` | **100** | Principale: se il cavo è collegato, tutto il traffico scorre qui |
| **Wi-Fi (Failover)** | `wlp3s0` | `28:37:37:14:af:d3` | `192.168.1.203` | **600** | Secondaria: sempre associata (5 GHz `AirTies_Air4960_KY34`), subentra all'istante se il cavo viene staccato |

### Configurazione Permanente Netplan (`/etc/netplan/01-netplan.yaml`)

```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    enp2s0f0:
      dhcp4: true
      dhcp4-overrides:
        route-metric: 100
      optional: true
  wifis:
    wlp3s0:
      dhcp4: true
      dhcp4-overrides:
        route-metric: 600
      optional: true
      access-points:
        "AirTies_Air4960_KY34":
          password: "********"
```

*Permessi file: `chmod 600 /etc/netplan/01-netplan.yaml` (root:root)*.

### Profili di Connessione SSH da URANO (`~/.ssh/config`)

```ssh-config
# Accesso automatico tramite Wi-Fi (o fallback)
Host albione
    HostName 192.168.1.203
    User vixco
    IdentityFile ~/.ssh/albione_ed25519
    IdentitiesOnly yes

# Accesso forzato su interfaccia cablata
Host albione-eth
    HostName 192.168.1.252
    User vixco
    IdentityFile ~/.ssh/albione_ed25519
    IdentitiesOnly yes

# Accesso forzato su interfaccia wireless
Host albione-wifi
    HostName 192.168.1.203
    User vixco
    IdentityFile ~/.ssh/albione_ed25519
    IdentitiesOnly yes
```

### Parametri Generali e Politiche di Isolamento

| Parametro | Dettaglio |
| :--- | :--- |
| **Hostname** | `albione` (`albione.local`) |
| **Gateway / Router LAN** | `192.168.1.254` (Subnet `/24` - `255.255.255.0`) |
| **Collaudo Failover** | Eseguito test di disconnessione cavo e riavvio da solo Wi-Fi: host operativo in 35s, latenza internet $5.6\text{ ms}$ |
| **Isolamento Nodi** | **DROP totale** verso CRONOS (`100.69.124.19`), MINERVA (`100.99.255.19`), URANO e CERBERO |
| **Porte LAN Aperte** | TCP 22 (SSH chiave Ed25519), TCP 445/139 (Samba), TCP 9090 (Cockpit), TCP 8080 (Filebrowser) |
