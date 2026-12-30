---
name: oneplus8t-nethunter
description: OnePlus 8T (kebab) 刷 crDroid 8.7 + Magisk + Kali NetHunter 2026.1 官方 4.19.226-NetHunter 内核、BL 解锁/MSM 排错、Monitor Mode (con_mode) 实测与一键状态核验。当用户提到一加 8T、kebab、NetHunter、Kali chroot、Monitor Mode、con_mode、MSM 9008 或 OPS 解锁时使用。
---

# OnePlus 8T × Kali NetHunter Agent Skill

## 使用前提
- 已阅读同目录 `AGENTS.md` 与 `manifest.json`。
- 用户设备为其自有或已获授权；所有 HARD GATE 操作必须暂停等待用户确认。

## 快速开始（Agent 第一次接触设备）

1. **定位仓库**：若 `$GUIDE_DIR` 不存在，运行：
   ```bash
   curl -fsSL https://raw.githubusercontent.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide/main/bootstrap.sh | bash
   ```
2. **状态核验**：
   ```bash
   bash "$GUIDE_DIR/scripts/verify_device.sh"
   ```
3. **按 `AGENTS.md` 的决策树定位阶段**，只推进当前阶段的下一步，不跳步。

## 分步执行流程

### Step 0 · 安全与连接确认
- 确认用户已在手机上授权 USB 调试（adb）与 Magisk Superuser → Shell。
- 检查 `adb devices -l` 或 `fastboot devices`；不主动重启设备，不主动断开连接。

### Step 1 · BL 与底层（HARD GATE）
- 只读检查：`fastboot getvar all`、`fastboot flashing get_unlock_ability`。
- 若为 `0`：按 `docs/01-bootloader-unlock.md` 准备 OPS `config` 补丁（`scripts/patch_ops_config.py`），**把 MSM 线刷与 `fastboot flashing unlock` 交给用户手动操作**。
- 底层必须为 OOS 11 `KB2000_21_210201`；若为 OOS 12 C.33 且要刷 crDroid 8.7，必须走 `docs/02-oos11-msm.md`。

### Step 2 · crDroid 8.7（HARD GATE 仅在 wipe/reset）
- 校验 ZIP SHA256（`manifest.json`）。
- 提取 `boot/dtbo/recovery/vbmeta/vbmeta_system/system/system_ext/product/vendor/odm`，确认 recovery 为完整 ~100 MB。
- 静态分区在 Android fastboot 刷；`fastboot reboot fastbootd` 后刷 5 个动态分区。
- `super` 元数据损坏时用 `scripts/build_super_empty.py` 生成空 sparse 镜像重建（需用户确认 `wipe-super`）。
- 首启 `Can't load Android system` → 用户手动 Factory data reset。

### Step 3 · Magisk + NetHunter 官方内核
- Magisk 30.7 修补 `boot.img` → `fastboot flash boot_a`。
- `su -c id` 验证 `uid=0(root) context=u:r:magisk:s0`。
- 安装 NetHunter 2026.1 full 模块与 4 个 App，确认 chroot `/data/local/nhsystem/kali-arm64`。
- 官方内核 `4.19.226-NetHunter`：先 `fastboot boot boot_ak3_nethunter.img` 临时引导验证，用户确认正常后再 `fastboot flash boot_a`。**禁止开机态运行 AnyKernel3**。

### Step 4 · NetHunter App 初始化
- 打开 App 完成初始化：Kernel Version 含 `4.19.226-NetHunter`，BusyBox `1.36.1-nethunter`，Root `30.7:MAGISKSU`，Kali Chroot Manager Running。
- HID/CAN 提示需在 USB Arsenal/CARsenal 启用属正常，不是错误。

### Step 5 · Monitor Mode 实测（可自主执行，仅被动抓包）
```bash
bash "$GUIDE_DIR/scripts/enable_monitor.sh"
bash "$GUIDE_DIR/scripts/monitor_test.sh"
bash "$GUIDE_DIR/scripts/disable_monitor.sh"
```
判定：`iw dev` 中 `wlan0 type monitor` + `airodump-ng` 产出非空 `.cap` 且看到 AP/STATION 行。
**不要使用 `iw dev wlan0 set type monitor`（-95）或 `airmon-ng start wlan0`（降级为 managed）**；必须用 `con_mode=4`。

## 异常处理速查
见 `docs/06-troubleshooting.md` 与 `README.md` 第 4 节根因表。

## 合规
仅被动抓包与状态验证；不得执行未授权主动注入/deauth 攻击。
