#!/usr/bin/env bash
# 恢复 managed 模式与 Android Wi-Fi
set -euo pipefail
export MSYS_NO_PATHCONV=1
ADB="${ADB:-adb}"

$ADB shell "su -c 'echo 0 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; sleep 1; ip link set wlan0 up; svc wifi enable; sleep 2'"
echo "=== con_mode ==="
$ADB shell "su -c 'cat /sys/module/wlan/parameters/con_mode'"
echo "=== iw dev ==="
$ADB shell "su -c 'iw dev'"
echo "=== wifi ==="
$ADB shell 'cmd wifi status | head -3'
