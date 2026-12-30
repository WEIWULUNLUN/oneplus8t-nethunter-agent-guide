#!/usr/bin/env bash
# OnePlus 8T NetHunter — 一键状态核验（只读，不修改设备）
set -uo pipefail
export MSYS_NO_PATHCONV=1

ADB="${ADB:-adb}"
pass=0; fail=0
check() {
  local label="$1" ok="$2" detail="$3"
  if [ "$ok" -eq 0 ]; then
    echo "[PASS] $label :: $detail"; pass=$((pass+1))
  else
    echo "[FAIL] $label :: $detail"; fail=$((fail+1))
  fi
}

echo "=== OnePlus 8T NetHunter Device Verify ==="
if ! command -v "$ADB" >/dev/null 2>&1; then
  echo "[FAIL] adb not found. Set ADB=/path/to/adb.exe"; exit 1
fi

DEV=$($ADB devices | awk 'NR>1 && $2=="device" {print $1; exit}')
if [ -n "$DEV" ]; then
  check "adb" 0 "connected $DEV"
else
  check "adb" 1 "no adb device (check USB debugging / 9008 / fastboot)"
  echo "--- fastboot ---"
  if command -v fastboot >/dev/null 2>&1; then
    fastboot devices || true
    fastboot flashing get_unlock_ability 2>&1 || true
  fi
  echo "Summary: PASS=$pass FAIL=$fail ; device not in ADB mode"
  exit 0
fi

sh() { $ADB shell "su -c '$1'" 2>/dev/null; }

uname_r=$($ADB shell 'uname -r' | tr -d '\r')
case "$uname_r" in
  *4.19.226-NetHunter*) check "kernel" 0 "$uname_r" ;;
  *) check "kernel" 1 "$uname_r (expected 4.19.226-NetHunter)" ;;
esac

build=$($ADB shell 'getprop ro.build.display.id' | tr -d '\r')
slot=$($ADB shell 'getprop ro.boot.slot_suffix' | tr -d '\r')
check "build" 0 "$build (slot $slot)"

root_id=$(sh 'id')
case "$root_id" in
  *uid=0*) check "root" 0 "$root_id" ;;
  *) check "root" 1 "$root_id (authorize Shell in Magisk Superuser)" ;;
esac

nh_ver=$($ADB shell 'dumpsys package com.offsec.nethunter | grep versionName | head -1' | tr -d '\r')
check "nethunter_app" 0 "${nh_ver:-not found}"

if sh 'test -f /data/local/nhsystem/kali-arm64/usr/sbin/airmon-ng && echo yes' | grep -q yes; then
  check "chroot" 0 "/data/local/nhsystem/kali-arm64 (airmon-ng present)"
else
  check "chroot" 1 "Kali chroot missing or airmon-ng not found"
fi

busybox=$(sh '/system/bin/busybox_nh --version 2>/dev/null | head -1')
check "busybox" 0 "${busybox:-not found}"

con_mode=$(sh 'cat /sys/module/wlan/parameters/con_mode 2>/dev/null')
if [ -n "$con_mode" ]; then
  check "con_mode_param" 0 "con_mode=$con_mode (4=monitor, 0=managed)"
else
  check "con_mode_param" 1 "missing /sys/module/wlan/parameters/con_mode (NetHunter kernel patch absent)"
fi

mon_line=$(sh 'iw dev' | grep -E 'Interface wlan0|type ' | tr '\n' ' ')
if echo "$mon_line" | grep -q "type monitor"; then
  check "monitor_mode" 0 "wlan0 type monitor"
else
  check "monitor_mode" 1 "wlan0 not in monitor mode ($mon_line)"
fi

wifi=$($ADB shell 'cmd wifi status 2>/dev/null | head -1' | tr -d '\r')
check "wifi" 0 "${wifi:-unknown}"

echo "--- Summary: PASS=$pass FAIL=$fail ---"
if [ "$fail" -eq 0 ]; then
  echo "Stage: FULLY READY (crDroid 8.7 + NetHunter kernel + Root + chroot)"
elif [ "$con_mode" = "4" ] && echo "$mon_line" | grep -q "type monitor"; then
  echo "Stage: MONITOR MODE ACTIVE (run monitor_test.sh then disable_monitor.sh)"
else
  echo "Stage: INCOMPLETE — see AGENTS.md decision tree and README.md section 4"
fi
