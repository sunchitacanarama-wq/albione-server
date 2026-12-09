#!/usr/bin/env bash
# ==============================================================================
# ALBIONE Zero-Token Local Healthcheck & Telemetry
# Monitora a costo zero: dischi, RAM, temperature CPU, ventole SMC, servizi critici
# ==============================================================================
set -eo pipefail

LOG_FILE="/var/log/albione_health.log"
STATUS_JSON="/opt/albione-docker/homepage/config/health.json"
mkdir -p "$(dirname "${STATUS_JSON}")"

DATE=$(date +"%Y-%m-%d %H:%M:%S")

# 1. Temperature e Ventola Apple SMC
CPU_TEMP=$(sensors 2>/dev/null | grep -m1 "Core 0" | awk '{print $3}' | tr -d '+°C' || echo "N/A")
FAN_RPM=$(sensors 2>/dev/null | grep -m1 "fan1" | awk '{print $2}' || echo "N/A")

# 2. Utilizzo RAM e Carico
RAM_USED=$(free -m | awk '/Mem:/ {print $3}')
RAM_TOTAL=$(free -m | awk '/Mem:/ {print $2}')
RAM_PERC=$(( RAM_USED * 100 / RAM_TOTAL ))
LOAD_AVG=$(awk '{print $1", "$2", "$3}' /proc/loadavg)

# 3. Spazio Dischi
STORAGE_USE=$(df -h /mnt/storage | awk 'NR==2 {print $5}' | tr -d '%')
HOME_USE=$(df -h /mnt/home | awk 'NR==2 {print $5}' | tr -d '%')
ROOT_USE=$(df -h / | awk 'NR==2 {print $5}' | tr -d '%')

# 4. Stato Servizi Critici (0 = OK, 1 = FALLITO)
check_service() {
    systemctl is-active --quiet "$1" && echo "active" || echo "failed"
}
SSHD_ST=$(check_service ssh)
SMBD_ST=$(check_service smbd)
DOCKER_ST=$(check_service docker)
MACFAN_ST=$(check_service macfanctld)
TAILSCALE_ST=$(tailscale status >/dev/null 2>&1 && echo "active" || echo "disconnected")

# 5. Scrittura stato JSON per integrazione web
cat << EOF > "${STATUS_JSON}"
{
  "timestamp": "${DATE}",
  "cpu_temp_c": "${CPU_TEMP}",
  "fan_rpm": "${FAN_RPM}",
  "ram_used_mb": ${RAM_USED},
  "ram_total_mb": ${RAM_TOTAL},
  "ram_perc": ${RAM_PERC},
  "load_avg": "${LOAD_AVG}",
  "disk_usage": {
    "storage_perc": ${STORAGE_USE},
    "home_perc": ${HOME_USE},
    "root_perc": ${ROOT_USE}
  },
  "services": {
    "ssh": "${SSHD_ST}",
    "samba": "${SMBD_ST}",
    "docker": "${DOCKER_ST}",
    "macfanctld": "${MACFAN_ST}",
    "tailscale": "${TAILSCALE_ST}"
  }
}
EOF
chmod 644 "${STATUS_JSON}"

# 6. Scrittura riga circolare nel log compatto
LOG_ENTRY="[${DATE}] CPU: ${CPU_TEMP}°C | Fan: ${FAN_RPM} RPM | RAM: ${RAM_PERC}% (${RAM_USED}/${RAM_TOTAL}MB) | Load: ${LOAD_AVG} | Disks: /=${ROOT_USE}% /home=${HOME_USE}% /storage=${STORAGE_USE}% | Svc: SSH=${SSHD_ST} SMB=${SMBD_ST} DOCKER=${DOCKER_ST} TS=${TAILSCALE_ST}"
echo "${LOG_ENTRY}" >> "${LOG_FILE}"

# Manteniamo il log a un massimo di 1000 righe per preservare l'SSD
tail -n 1000 "${LOG_FILE}" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "${LOG_FILE}"
