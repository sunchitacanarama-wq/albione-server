# Specifiche Servizi Docker & Web Console (services_docker.md)

Questo documento elenca le caratteristiche tecniche, le allocazioni di risorse, le porte di ascolto e i volumi dei servizi web attivi su **ALBIONE**.

---

## 1. Allocazione Risorse (Budget 8 GB RAM)

Il Mac mini dispone di **7.7 GB** di memoria RAM fisica utilizzabile. Per garantire che il server rimanga ultra-reattivo e che il kernel abbia a disposizione oltre **7.0 GB di memoria cache** per i trasferimenti di rete Samba a velocità Gigabit, ogni servizio è vincolato a limiti precisi:

```
+-------------------------------------------------------------+
|                     RAM TOTALE (7.7 GB)                     |
+-------------------------------------------------------------+
| OS Linux + Daemons (SSH, Samba, macfanctl): ~650 MB         |
| Homepage Container:                         ~110 MB (cap 250)|
| Filebrowser Container:                      ~ 12 MB (cap 350)|
| Cockpit Web Console:                        ~ 15 MB          |
| BorgBackup (durante l'esecuzione notturna): ~400 MB (nice 19)|
|                                                             |
| MEMORIA DISPONIBILE / FILE CACHE I/O:      > 6.5 GB         |
+-------------------------------------------------------------+
```

---

## 2. Dettaglio Servizi Web

### 1. Homepage Dashboard
* **Container Name**: `albione-homepage`
* **Immagine Docker**: `ghcr.io/gethomepage/homepage:latest`
* **Porta Esterna**: `3000` (HTTP)
* **Percorso Dati**: `/opt/albione-docker/homepage/config` (su SSD per consentire lo spindown HDD)
* **Limiti Compose**: `memory: 250M`, `cpus: '0.8'`
* **Stato Salute**: Configurato con healthcheck integrato, stato `healthy`.

### 2. Filebrowser Web Manager
* **Container Name**: `albione-filebrowser`
* **Immagine Docker**: `filebrowser/filebrowser:latest`
* **Porta Esterna**: `8080` (HTTP)
* **Percorso Dati**: `/opt/albione-docker/filebrowser/` (su SSD per evitare risvegli dell'HDD USB)
* **Volumi Montati**:
  * `/mnt/home/users` -> `/srv/users` (accesso alle cartelle personali degli utenti)
  * `/mnt/storage/shared` -> `/srv/shared` (accesso alla cartella comune di famiglia)
* **Limiti Compose**: `memory: 350M`, `cpus: '1.0'`
* **Stato Salute**: Attivo in stato `healthy`, consumo a riposo ~11 MB RAM.

### 3. Cockpit Web Console
* **Modalità Esecuzione**: Nativo di sistema (pacchetto `cockpit` + `cockpit-pcp`)
* **Porta Esterna**: `9090` (HTTPS)
* **Accesso**: Socket systemd `cockpit.socket` on-demand
* **Integrazioni Hardware**: Sensori termici `applesmc`, interfaccia ventola `fan1`, metriche dischi LVM e SMART.
