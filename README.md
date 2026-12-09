# ALBIONE Server — Configuration as Code & Documentation

Repository privato di documentazione, configurazioni di sistema sanitizzate e procedure Disaster Recovery per il server autonomo **ALBIONE** (Apple Mac mini Mid 2011 `Macmini5,1` / `A1347` — Ubuntu Server 24.04 LTS).

---

## Architettura Sintetica
* **Hardware**: Intel Core i5-2415M (2C/4T), 8 GB DDR3, SSD Lexar 256 GB (`/` + `/mnt/home` + `/opt/albione-docker`), HDD Hitachi 500 GB USB (`/mnt/storage`).
* **Rete & Isolamento**: Dual-link Netplan DHCP (Ethernet metrica 100, Wi-Fi metrica 600) + **Tailscale isolato** (`sunchitacanarama@gmail.com` → `100.113.80.34`), UFW attivo con isolamento assoluto da CRONOS/MINERVA/CERBERO.
* **Utenti & Storage**: Gruppo `albione-family` (`laura`, `vilius`, `jonas`, `sofia`, admin `vixco`), directory private `0700`, condivisa `2770` SGID, Samba SMB3 cifrato.
* **Servizi Web**:
  * **Filebrowser ("ALBIONE Cloud")** `:8080` — 5 profili isolati (`Personale/` + `Famiglia/`) + ACL POSIX.
  * **Linux Cockpit + PCP** `:9090` — telemetria nativa hardware Apple SMC.
  * **Homepage Dashboard** `:3000` — cruscotto risorse SSD.
  * **Cockpit HTML locale**: [albione_cockpit.html](albione_cockpit.html).
* **Risparmio Energetico & Backup**: `macfanctld` (2000–5500 RPM), `ondemand`, `vm.swappiness=10`, spindown HDD USB a **15 minuti** (`hd-idle -i 900 -a sda -i 0` + `hdparm -S 180`), **BorgBackup cifrato** (`repokey-blake2`) alle 03:30 AM e monitoraggio locale Zero-Token ogni 5 min.

---

## Distribuzione Rapida Chiave SSH (Endpoint `.keys`)
Le chiavi pubbliche autorizzate dell'account `sunchitacanarama-wq` sono esposte su:
```text
https://github.com/sunchitacanarama-wq.keys
```
Su Ubuntu/Debian è sufficiente:
```bash
ssh-import-id gh:sunchitacanarama-wq
```

---

## Contenuto del Repository
* `system_configs/` — Snapshot sanitizzato di `/etc/netplan`, `/etc/samba`, `/etc/macfanctl.conf`, `/etc/default/hd-idle`, `/etc/ssh/sshd_config.d`, unità systemd, script `/usr/local/bin/albione_*.sh` e stack Docker `/opt/albione-docker`. *(Nessun segreto, `.env`, passphrase Borg o password Wi-Fi è incluso nel repository.)*
* `albione_architecture.md`, `albione_setup_guide.md`, `users_and_shares.md`, `services_docker.md`, `albione_backup_plan.md`, `github_key_gen.md` — Documentazione completa.
* `albione_cockpit.html` — Plancia HTML autonoma con switch Tailscale/LAN.
* `punch_list.md` & `journal.md` — Tracciamento operativo completo (100%).
