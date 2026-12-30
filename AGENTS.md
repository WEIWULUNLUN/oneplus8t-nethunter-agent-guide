# AGENTS.md — OnePlus 8T NetHunter 安装/排错执行契约

本文件供 AI Agent（WorkBuddy / Claude Code / Codex / OpenCode / 任何支持 AGENTS.md 的智能体）读取。**先读本文件，再读 `manifest.json` 与 `SKILL.md`。**

## 1. 适用范围与硬性边界

- 设备：OnePlus 8T（`kona / kebab`，KB2000 / KB2005），A/B + Virtual A/B + `super` 动态分区。
- 目标：BL 解锁 → OOS 11 底层 → crDroid 8.7 → Magisk 30.7 → NetHunter 2026.1 官方 `4.19.226-NetHunter` 内核 → Monitor Mode 实测。
- **仅限用户自有或已获明确授权的设备与无线环境**。不得指导未授权网络攻击、破解他人设备或主动注入攻击。

### HARD GATES（必须暂停并等待用户明确确认/手动执行）

以下操作**禁止 Agent 自主执行**，只能给出精确命令与后果说明，由用户确认或手动完成：
1. `fastboot flashing unlock` / `unlock_critical`（需用户在手机屏幕手动按音量键确认）
2. MSM / EDL 9008 线刷（驱动、COM 口、OPS 包选择由用户掌控；Agent 只能准备/校验文件与给出操作步骤）
3. `fastboot erase`、`fastboot -w`、`wipe-super`、Factory data reset（会清空用户数据）
4. 覆盖 `/system`、`/apex`、`/vendor` 等开机态挂载分区

Agent **可以自主执行**：下载与哈希校验、ADB/Fastboot 只读状态查询、离线合成 boot 镜像、生成命令清单、Monitor Mode 开关与被动抓包验证、失败原因诊断。

## 2. 一键入口

```bash
# 获取仓库 + 依赖检查
curl -fsSL https://raw.githubusercontent.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide/main/bootstrap.sh | bash

# 顺便安装为 Agent Skill
bash ~/.local/share/op8t-nethunter-guide/bootstrap.sh --install-skill
```

仓库变量：`GUIDE_DIR` 可覆盖默认路径 `~/.local/share/op8t-nethunter-guide`。

## 3. 读取顺序

1. `AGENTS.md`（本文件：契约）
2. `manifest.json`（机器可读版本、校验值、判定条件）
3. `SKILL.md`（分步决策树）
4. `README.md`（根因与背景）
5. `docs/01..06`（需要深入某阶段时再读）；`docs/07-downloads.md`（需要下载任何镜像、ROM、工具或校验值时读，本仓库不镜像大文件）

## 4. 状态判定决策树（先检测，再行动）

永远先运行 `bash scripts/verify_device.sh`，按结果定位阶段：

| 检测结果 | 判定 | 下一步 |
|---|---|---|
| `adb devices` 无设备，屏幕黑屏且 PC 显示未知 USB 设备 | 9008/EDL 或掉线 | 让用户检查设备管理器 COM 口；进入 `docs/01`、`docs/02`，MSM 由用户操作 |
| `fastboot devices` 有设备；`flashing get_unlock_ability=0` | BL 重锁 | `docs/01`：修补 OPS `config` → MSM 线刷 → `fastboot flashing unlock`（人工确认） |
| 内核 `4.19.248-crDroid+` / 非 `4.19.226-NetHunter` | 官方 NetHunter 内核未刷入 | `docs/04`：先 `fastboot boot` 临时引导 `boot_ak3_nethunter.img` 验证，再 `fastboot flash boot_a` |
| `uname -a` 显示 `Linux kali` | 主机名，不是内核 | 必须核对 `4.19.226-NetHunter`、`/sys/module/wlan/parameters/con_mode` |
| `su -c id` 报 `Permission denied` | Magisk 未给 Shell 授权 | 让用户在 Magisk App → Superuser 给 Shell 授权 |
| `con_mode` 不存在或 `wlan0` 不能变 monitor | 内核补丁缺失 | 回 `docs/04` 刷官方 `4.19.226-NetHunter` |
| `con_mode=4` 且 `iw dev` 为 `type monitor` | 监控模式已开启 | 运行 `scripts/monitor_test.sh` 验证被动抓包，再 `disable_monitor.sh` 恢复 |

## 5. 不可违背的技术事实（来自实战，不要凭直觉推翻）

1. **QCA6390 的 monitor 模式只走 `/sys/module/wlan/parameters/con_mode`**（`4` 开、`0` 关），`iw dev wlan0 set type monitor` 必定 `-95`，`airmon-ng` 会报「NOT in monitor mode」。这是 NetHunter App 开关的真实实现。
2. **crDroid 8.7 需要 OOS 11 底层**，在 OOS 12 C.33 上必报「系统文件破坏无法开机」；Fastboot 受 Critical Partitions 保护无法降级 `xbl/abl/tz/hyp/dsp/bluetooth`。
3. **MSM 线刷会重锁 BL 并清零 `get_unlock_ability`**，需修补 OPS `config` 分区并重算 XML SHA256 与 `md5sum_pack.md5`。
4. **动态分区必须在 `fastbootd`（`is-userspace: yes`）下刷** `system/system_ext/product/vendor/odm`。
5. **`Linux kali` 是主机名**；内核真伪只看 `4.19.226-NetHunter` 与 `/sys/module/wlan/parameters/con_mode`。
6. **禁止开机态运行 AnyKernel3 刷写**，会破坏 `/apex`、`/system`；刷 boot 必须在 Fastboot 离线状态。
7. **未经临时引导验证，不要否定官方内核**。本次曾因 OOS 12 失败经历误判 `4.19.226-NetHunter` 与 crDroid 8.7 不兼容，实际 `fastboot boot` 一次成功。

## 6. 输出规范

每步输出：**执行的命令 → 关键回显 → PASS/FAIL 判定 → 下一步**。遇到 HARD GATE 时输出清晰的人工操作指引并停止，不要猜测或强行继续。

## 7. 一键安装后的调用示例

```text
用户：按 oneplus8t-nethunter 技能检查我的手机现在到哪一步了
Agent：读取 SKILL.md → 运行 scripts/verify_device.sh → 给出阶段判定与下一步（涉及 HARD GATE 则停下来等确认）
```
