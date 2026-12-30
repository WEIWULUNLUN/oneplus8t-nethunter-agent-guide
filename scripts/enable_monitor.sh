#!/usr/bin/env bash
# 开启 QCA6390 / QCACLD3.0 monitor 模式（NetHunter con_mode=4）
set -euo pipefail
export MSYS_NO_PATHCONV=1
ADB="${ADB:-adb}"

$ADB shell "su -c 'cmd wifi set-wifi-enabled disabled; sleep 1; stop wpa_supplicant 2>/dev/null; killall wpa_supplicant 2>/dev/null; \
echo 4 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; sleep 1; ip link set wlan0 up; sleep 2'"
echo "=== con_mode ==="
$ADB shell "su -c 'cat /sys/module/wlan/parameters/con_mode'"
echo "=== iw dev ==="
$ADB shell "su -c 'iw dev'"
