# 05 · Monitor Mode：`con_mode` 原理与真实抓包实测

## 1. 为什么 `iw` 与 `airmon-ng` 会失败

本机无线芯片为 **QCA6390**（`cnss_pci`，QCACLD3.0）。`iw list` 虽然列出 `monitor` 支持，但直接切换会失败：

```bash
iw dev wlan0 set type monitor
# command failed: Operation not supported on transport endpoint (-95)

iw phy phy0 interface add mon0 type monitor
# 返回 0，但 iw dev 中 mon0 仍是 type managed

chroot ... airmon-ng start wlan0
# Newly created monitor mode interface wlan0mon is *NOT* in monitor mode. Removing...
```

即使停掉 `wpa_supplicant`、删除 `p2p0` 与 `wifi-aware0`，结果仍然一样。原因是该驱动/内核补丁不通过 cfg80211 `change_interface` 切 monitor。

## 2. 真正开关：从 NetHunter App 反编译确认

NetHunter App（`com.offsec.nethunter` 2026.1）的 "Start wlan0 in monitor mode" 实际执行：

```bash
su -c 'CON_MODE_PATH=$(find /sys/module/*/parameters/con_mode 2>/dev/null | head -n 1);
if [ -f "$CON_MODE_PATH" ]; then
  CURRENT_MODE=$(cat "$CON_MODE_PATH");
  if [ "$CURRENT_MODE" = "4" ]; then echo "Monitor mode enabled already"; else
    echo 4 > "$CON_MODE_PATH";
    ip link set wlan0 down;
    ip link set wlan0 up;
    echo "Done!";
  fi;
else echo "Your device is not QCACLD3.0 or does not support monitor mode!"; fi'
```

停止命令是 `echo 0 > "$CON_MODE_PATH"` + `ip link set wlan0 down/up` + `svc wifi enable`。
本机路径为 **`/sys/module/wlan/parameters/con_mode`**（`4` = monitor，`0` = managed）。

## 3. 一键脚本（本仓库）

```bash
bash scripts/enable_monitor.sh     # 关闭 Wi-Fi、停 wpa_supplicant、con_mode=4
bash scripts/verify_device.sh      # 核对 iw dev 中 type monitor
bash scripts/monitor_test.sh       # airodump-ng 被动抓包 18 秒并校验 .cap
bash scripts/disable_monitor.sh    # con_mode=0、恢复 Wi-Fi
```

等价手动命令：

```bash
su -c 'cmd wifi set-wifi-enabled disabled; stop wpa_supplicant; killall wpa_supplicant'
su -c 'echo 4 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; sleep 1; ip link set wlan0 up'
su -c 'iw dev'
# 期望：Interface wlan0 ... type monitor
```

## 4. 实测证据（2026-12-29）

chroot 内执行：
```bash
chroot /data/local/nhsystem/kali-arm64 /bin/bash -lc \
  "export PATH=/usr/sbin:/usr/bin:/sbin:/bin; airodump-ng -c 1 -w /captures/monitortest2 wlan0"
```

18 秒结果：
- `monitortest2-01.cap`：3,495 字节，pcap magic `d4c3b2a1`，**90 个 802.11 帧**
- 识别 2 个 AP（MAC 已脱敏）：`00:94:EC:46:81:xx`（ESSID `401`，WPA2/CCMP，6 beacons + 4 data）、`00:94:EC:46:81:yy`（3 beacons）
- 识别 1 个客户端：`18:D0:C5:F1:4E:zz`（13 frames）

> 提示：`airodump-ng` 输出被 `head` 截断会因 SIGPIPE 得到 0 字节 `.cap`；让进程自然结束（如 `timeout 18`）才能正确落盘。

## 5. 恢复日常网络

```bash
su -c 'echo 0 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; sleep 1; ip link set wlan0 up; svc wifi enable'
```
核对：`cat /sys/module/wlan/parameters/con_mode` = `0`，`iw dev` 为 `type managed`，`wpa_supplicant` 已运行。

## 6. 合规
本教程仅演示**被动抓包**以验证监控模式生效；不包含主动注入、deauth 或未授权测试指导。
