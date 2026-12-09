#!/usr/bin/env bash
set -eo pipefail

export BORG_REPO="/mnt/storage/backups/borg-repo"
export BORG_PASSPHRASE=$(cat /etc/albione_borg_passphrase)
export BORG_RELOCATED_REPO_ACCESS_IS_OK=yes
export BORG_UNKNOWN_UNENCRYPTED_REPO_ACCESS_IS_OK=no

LOG_FILE="/var/log/albione_backup.log"
DATE=$(date +%Y-%m-%d_%H%M%S)
ARCHIVE_NAME="albione_${DATE}"

echo "=== Inizio Backup Borg: ${DATE} ===" >> "${LOG_FILE}"

# Esecuzione del backup con compressione lz4 (massima velocita e basso impatto CPU)
borg create --verbose --stats --compression lz4 \
    --exclude "/mnt/home/*/.cache" \
    --exclude "/opt/albione-docker/filebrowser/filebrowser.db" \
    "${BORG_REPO}::${ARCHIVE_NAME}" \
    /mnt/home/users \
    /mnt/storage/shared \
    /opt/albione-docker \
    /etc >> "${LOG_FILE}" 2>&1

echo "=== Politica di Retention e Pruning ===" >> "${LOG_FILE}"
borg prune --verbose --list \
    --keep-daily=7 \
    --keep-weekly=4 \
    --keep-monthly=12 \
    "${BORG_REPO}" >> "${LOG_FILE}" 2>&1

echo "=== Verifica Integrita Compatta ===" >> "${LOG_FILE}"
borg compact "${BORG_REPO}" >> "${LOG_FILE}" 2>&1

echo "=== Backup Completato con Successo: $(date) ===" >> "${LOG_FILE}"
