#!/bin/sh
. common.sh
headers() {
    if test -n "$1"; then printf 'Status: %s\r\n' "$1"; fi
    printf 'Cache-Control: no-store\r\nContent-Type: application/json\r\n\r\n'
}
if ! check_cookie passive; then
    headers '403 Forbidden'
    echo '{"error":"login"}'
    exit 0
fi
case "$QUERY_STRING" in
    range=900|range=3600|range=21600|range=86400|range=604800) ;;
    *) headers '400 Bad Request'; echo '{"error":"range"}'; exit 0 ;;
esac
headers ''
/usr/sbin/altf-monitor --json "${QUERY_STRING#range=}" || printf '{"error":"unavailable"}\n'
