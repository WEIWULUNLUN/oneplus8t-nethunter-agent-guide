#!/usr/bin/env bash
# 被动抓包验证 monitor 模式（仅用于自有/授权无线环境）
set -euo pipefail
export MSYS_NO_PATHCONV=1
ADB="${ADB:-adb}"
SECONDS_ARG="${1:-18}"
CHANNEL="${2:-1}"
CHROOT="${CHROOT:-/data/local/nhsystem/kali-arm64}"

echo "=== Pre-check: iw dev ==="
$ADB shell "su -c 'iw dev'" | grep -E 'Interface wlan0|type ' || true
if ! $ADB shell "su -c 'iw dev'" | grep -q 'type monitor'; then
  echo "ERROR: wlan0 is not in monitor mode. Run enable_monitor.sh first." >&2
  exit 1
fi

echo "=== airodump-ng passive capture (${SECONDS_ARG}s, ch ${CHANNEL}) ==="
$ADB shell "su -c 'timeout ${SECONDS_ARG} chroot ${CHROOT} /bin/bash -lc \"export PATH=/usr/sbin:/usr/bin:/sbin:/bin; airodump-ng -c ${CHANNEL} -w /captures/agent_monitortest wlan0\" > /data/local/tmp/agent_airodump.log 2>&1; echo RC=\$?; ls -lh ${CHROOT}/captures/agent_monitortest*; echo === CSV ===; cat ${CHROOT}/captures/agent_monitortest-01.csv; echo === LOG TAIL ===; tail -8 /data/local/tmp/agent_airodump.log'"
