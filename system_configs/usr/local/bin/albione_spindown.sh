#!/usr/bin/env bash
# ==============================================================================
# ALBIONE Mechanical Disk Spin-Down Manager (Regolabile)
# Gestisce dinamicamente hd-idle + /etc/hdparm.conf per tutti i dischi ROTA=1
# Uso:
#   sudo albione-spindown status
#   sudo albione-spindown set <MINUTI>   (es. 15, 20, 30, 60 | 0 = off)
#   sudo albione-spindown off
#   sudo albione-spindown now [sdb|sdc|all]
# ==============================================================================
set -eo pipefail

CONF_FILE="/etc/albione_spindown.conf"
HD_IDLE_DEFAULT="/etc/default/hd-idle"
HDPARM_CONF="/etc/hdparm.conf"

if [[ -f "$CONF_FILE" ]]; then
    # shellcheck disable=SC1090
    source "$CONF_FILE"
fi
SPINDOWN_MINUTES="${SPINDOWN_MINUTES:-15}"
EXCLUDED_DISKS="${EXCLUDED_DISKS:-sda}"
LOG_FILE="${LOG_FILE:-/var/log/hd-idle.log}"

# Converte minuti nel codice ATA -S di hdparm (1..240 = 5s*n; 241..251 = 30min*(n-240))
minutes_to_hdparm() {
    local m="$1"
    if (( m <= 0 )); then
        echo 0
    elif (( m <= 20 )); then
        echo $(( m * 12 ))
    elif (( m <= 330 )); then
        local steps=$(( (m + 29) / 30 ))
        echo $(( 240 + steps ))
    else
        echo 251
    fi
}

list_mechanical_disks() {
    lsblk -dn -o NAME,ROTA | awk '$2 == 1 {print $1}'
}

apply_config() {
    local mins="$1"
    if ! [[ "$mins" =~ ^[0-9]+$ ]]; then
        echo "ERRORE: specificare un numero intero di minuti >= 0 (es. 15, 30, 0)." >&2
        exit 1
    fi

    local secs=$(( mins * 60 ))
    local hdparm_val
    hdparm_val=$(minutes_to_hdparm "$mins")

    # 1. Salva configurazione master
    cat << EOF > "$CONF_FILE"
# ALBIONE Mechanical Disk Spin-Down Configuration
# Tempo di inattivita in MINUTI prima dello standby (default: 15 | 0 = disabilitato)
SPINDOWN_MINUTES=${mins}
# Dischi SSD/sistema esclusi dallo spindown (separati da spazio)
EXCLUDED_DISKS="${EXCLUDED_DISKS}"
# File di log su SSD
LOG_FILE="${LOG_FILE}"
EOF
    chmod 644 "$CONF_FILE"

    # 2. Costruisce opzioni hd-idle escludendo esplicitamente tutti gli SSD/EXCLUDED_DISKS
    local excl_opts=""
    for d in $EXCLUDED_DISKS; do
        excl_opts="${excl_opts} -a ${d} -i 0"
    done
    # Aggiunge anche eventuali altri SSD (ROTA=0) non gia in EXCLUDED_DISKS
    while read -r ssd; do
        [[ -z "$ssd" ]] && continue
        if [[ " $EXCLUDED_DISKS " != *" $ssd "* ]]; then
            excl_opts="${excl_opts} -a ${ssd} -i 0"
        fi
    done < <(lsblk -dn -o NAME,ROTA | awk '$2 == 0 {print $1}')

    if (( mins == 0 )); then
        cat << EOF > "$HD_IDLE_DEFAULT"
# Generato automaticamente da albione-spindown (DISABILITATO: 0 min)
START_HD_IDLE=false
HD_IDLE_OPTS="-i 0 -l ${LOG_FILE}"
EOF
        systemctl stop hd-idle || true
    else
        cat << EOF > "$HD_IDLE_DEFAULT"
# Generato automaticamente da albione-spindown (${mins} minuti = ${secs}s)
START_HD_IDLE=true
HD_IDLE_OPTS="-i ${secs}${excl_opts} -l ${LOG_FILE}"
EOF
        systemctl enable hd-idle >/dev/null 2>&1 || true
        systemctl restart hd-idle
    fi

    # 3. Aggiorna blocco dinamico in /etc/hdparm.conf per tutti i dischi meccanici (by-id)
    sed -i '/# BEGIN ALBIONE SPINDOWN/,/# END ALBIONE SPINDOWN/d' "$HDPARM_CONF"
    sed -i '/# ALBIONE Mechanical USB HDD/,+4d' "$HDPARM_CONF"
    {
        echo ""
        echo "# BEGIN ALBIONE SPINDOWN (${mins} min -> hdparm -S ${hdparm_val})"
        while read -r disk; do
            [[ -z "$disk" ]] && continue
            byid=$(find /dev/disk/by-id -maxdepth 1 -lname "*/${disk}" ! -name 'wwn-*' | head -n 1 || true)
            target="${byid:-/dev/${disk}}"
            echo "${target} {"
            echo "    spindown_time = ${hdparm_val}"
            echo "}"
            hdparm -S "${hdparm_val}" "/dev/${disk}" >/dev/null 2>&1 || true
        done < <(list_mechanical_disks)
        echo "# END ALBIONE SPINDOWN"
    } >> "$HDPARM_CONF"

    sleep 1
    SPINDOWN_MINUTES="$mins"
    echo "Configurazione spindown applicata: ${mins} minuti (${secs}s | hdparm -S ${hdparm_val})."
    show_status
}

show_status() {
    echo "============================================================"
    echo "  ALBIONE MECHANICAL DISK SPIN-DOWN STATUS"
    echo "============================================================"
    echo "Timeout configurato : ${SPINDOWN_MINUTES} minuti ($(( SPINDOWN_MINUTES * 60 ))s)"
    echo "Dischi esclusi (SSD): ${EXCLUDED_DISKS}"
    echo ""
    echo "--- Dischi Fisici Rilevati (ROTA=1 Meccanici | ROTA=0 SSD) ---"
    lsblk -d -o NAME,ROTA,TRAN,SIZE,MODEL
    echo ""
    echo "--- Demone hd-idle (Verifica PID & /proc/cmdline) ---"
    if pgrep -x hd-idle >/dev/null 2>&1; then
        for p in $(pgrep -x hd-idle); do
            echo "ATTIVO | PID=${p} | CMDLINE=$(tr '\0' ' ' < /proc/${p}/cmdline)"
        done
    else
        echo "NON ATTIVO (spindown disabilitato o servizio fermo)"
    fi
    echo ""
    echo "--- Processi con File Aperti su /mnt/storage ---"
    local openf
    openf=$(lsof +f -- /mnt/storage 2>/dev/null | head -n 10 || true)
    if [[ -z "$openf" ]]; then
        echo "0 file aperti su /mnt/storage (HDD libero di entrare in standby)"
    else
        echo "$openf"
    fi
    echo ""
    echo "--- Ultimi 8 Eventi Spin-Down / Spin-Up (${LOG_FILE}) ---"
    tail -n 8 "$LOG_FILE" 2>/dev/null || echo "(nessun evento registrato)"
}

spindown_now() {
    local target="${1:-all}"
    if [[ "$target" == "all" ]]; then
        while read -r disk; do
            [[ -z "$disk" ]] && continue
            echo "Invio standby immediato a /dev/${disk}..."
            hd-idle -t "$disk" && echo "  -> /dev/${disk}: STANDBY OK"
        done < <(list_mechanical_disks)
    else
        echo "Invio standby immediato a /dev/${target}..."
        hd-idle -t "$target" && echo "  -> /dev/${target}: STANDBY OK"
    fi
}

case "${1:-status}" in
    status)
        show_status
        ;;
    set)
        if [[ -z "${2:-}" ]]; then
            echo "Uso: sudo albione-spindown set <MINUTI>  (es. 15, 20, 30, 0)" >&2
            exit 1
        fi
        apply_config "$2"
        ;;
    off|disable)
        apply_config 0
        ;;
    now|standby)
        spindown_now "${2:-all}"
        ;;
    *)
        echo "Uso: sudo albione-spindown {status | set <MINUTI> | off | now [sdb|sdc|all]}"
        exit 1
        ;;
esac
