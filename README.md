# OnePlus 8T (kebab) × Kali NetHunter 2026.1 实战教程（含 AI Agent 一键获取/安装）

> **适用对象**：一加 8T（代号 `kona / kebab`，KB2000 / KB2005）机主，以及需要按步骤自动执行、核对、排错的 AI Agent。
> **本文记录的是一次完整实战**：从 BL 重锁、MSM 9008、AVB Critical Partitions 拦截，到 crDroid 8.7 + 官方 NetHunter 内核 + Magisk Root + Kali chroot + Monitor Mode 真实抓包成功。
> **合法声明**：本教程仅用于**自己拥有或已获明确书面授权**的设备与无线环境，仅涵盖系统刷写、 Root、监控模式与被动抓包验证；不得用于未授权访问、攻击他人网络或设备。

---

## 0. TL;DR — 最终验证可用的组合

| 项目 | 最终值 |
|---|---|
| 设备 | OnePlus 8T / `kebab`（A/B + Virtual A/B + `super` 动态分区） |
| 底层固件 | OOS 11 `KB2000_21_210201`（由 MSM OPS `kebab_15_O.12_210201.ops` 线刷） |
| 系统 | crDroid 8.7 / Android 12，`SQ3A.220705.003.A1`，槽位 `_a` |
| Bootloader | 已解锁，`flashing get_unlock_ability = 1` |
| 内核 | **`4.19.226-NetHunter`**（`flypatriot@kali`，AnyKernel3 刷入的官方 NetHunter 内核） |
| Root | Magisk **30.7**，Shell 已授权 `uid=0(root) context=u:r:magisk:s0` |
| Kali | NetHunter Magisk 模块 1.4.0 + 4 个 App，chroot `/data/local/nhsystem/kali-arm64`（Kali 2026.1 full） |
| Monitor Mode | **实测通过**：`/sys/module/wlan/parameters/con_mode = 4`，`wlan0 type monitor`，18 秒抓到 90 个 802.11 帧 |

**最关键的一条经验**：本机 QCA6390 的 monitor 模式**不能用 `iw dev wlan0 set type monitor` 打开**（必报 `-95`），NetHunter App 的开关实际写的是内核补丁参数 `con_mode`：

```bash
su -c 'echo 4 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; ip link set wlan0 up'
# 恢复：echo 0 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; ip link set wlan0 up; svc wifi enable
```

**第二条关键经验**：crDroid 8.7（A12，基于 OOS 11 底层）**无法在 OOS 12 C.33 底层上启动**，反复报「系统文件破坏无法开机」。Fastboot 下 Critical Partitions 会拒绝降级 `xbl/abl/tz/hyp/dsp/bluetooth`，必须走 EDL/9008 + MSM 线刷 OOS 11 底层。

---

## 1. Agent 一键获取与安装

### 1.1 一键拉取本教程（给任何 Agent / 终端）

```bash
curl -fsSL https://raw.githubusercontent.com/WEIWULUNLUN/oneplus8t-nethunter-agent-guide/main/bootstrap.sh | bash
```

`bootstrap.sh` 会：
1. 把仓库克隆到 `~/.local/share/op8t-nethunter-guide`（可用 `GUIDE_DIR` 覆盖）；
2. 检查 `adb / fastboot / python3 / curl` 是否可用；
3. 输出 `AGENTS.md`、`SKILL.md`、`manifest.json` 的路径与设备状态检测命令。

### 1.2 一键安装为 Agent Skill（可选）

```bash
bash ~/.local/share/op8t-nethunter-guide/bootstrap.sh --install-skill
```

支持目标（自动探测已存在目录）：
- WorkBuddy：`~/.workbuddy/skills/oneplus8t-nethunter/`
- Claude Code：`~/.claude/skills/oneplus8t-nethunter/`
- Codex / OpenCode：`~/.codex/skills/oneplus8t-nethunter/`

安装后，Agent 只需读取 `SKILL.md` 即可按决策树推进，不必重新理解全部踩坑记录。

### 1.3 Agent 读取顺序（强制）

```
AGENTS.md        → 执行契约、安全边界、必须人工确认的点
manifest.json    → 机器可读的版本、校验值、命令与通过条件
SKILL.md         → 分步执行流程与决策树
README.md        → 完整背景与根因
docs/*.md        → 分阶段细节与排错
```

> **安全边界**：Agent 可以自动**下载、校验、检测状态、生成命令、验证结果**；但「解锁 BL」「MSM 线刷」「`fastboot erase / -w`」「factory data reset」这几类不可逆操作**必须暂停并等待用户明确确认或由用户手动执行**。详见 `AGENTS.md`。

---

## 2. 目录结构

```
.
├── README.md                  # 本文件：完整实战总结
├── AGENTS.md                  # Agent 执行契约与人工确认门
├── SKILL.md                   # 可安装的 Agent Skill
├── manifest.json              # 机器可读清单（版本/校验/命令/断言）
├── bootstrap.sh               # Agent 一键获取 + 安装 Skill
├── docs/
│   ├── 01-bootloader-unlock.md   # BL 状态、OPS config 补丁、解锁
│   ├── 02-oos11-msm.md           # MSM 9008 底层与 super 元数据修复
│   ├── 03-crdroid87.md           # crDroid 8.7 分区刷写与首启
│   ├── 04-magisk-nethunter.md    # Magisk 30.7 + NetHunter 内核 + chroot
│   ├── 05-monitor-mode.md        # con_mode 原理与抓包实测
│   ├── 06-troubleshooting.md     # 全部踩坑根因与恢复方案
│   └── 07-downloads.md           # 全部官方下载地址、镜像与校验值清单
├── scripts/
│   ├── verify_device.sh          # 一键核对设备当前状态
│   ├── enable_monitor.sh         # 开启 monitor（con_mode=4）
│   ├── disable_monitor.sh        # 恢复 managed（con_mode=0）
│   ├── monitor_test.sh           # airodump-ng 被动抓包实测
│   ├── patch_ops_config.py       # OPS config 解锁标志补丁（通用化）
│   ├── build_super_empty.py      # 构造空 super sparse 元数据（通用化）
│   └── build_nh_boot.py          # 离线合成本地 Magisk ramdisk + NetHunter 内核
├── tools/                        # 实战辅助脚本存档（已脱敏，见 tools/README.md）
│   ├── opscrypto.py              # B.Kerler OPS 加解密（MIT）
│   ├── sahara_probe.py           # 9008/Sahara 串口探测
│   ├── patch_ops_config_original.py / download_range_direct.py / range_resume.py ...
└── assets/                       # 关键小文件样本与 9008 驱动（见 assets/README.md）
    ├── config_patched.bin / ops_patch_backup.bin / super_empty_kebab.img
    ├── captures/monitortest2-01.cap
    └── qc-driver/                # Qualcomm 9008/ADB Windows 驱动
```

---

## 3. 完整流程概览

### 阶段 A — 准备与校验
- 下载官方 OTA / NetHunter full 包 / crDroid 8.7，先算 SHA256 再动手。
- 国内网络慢时用 `aria2c` + 代理 + HTTP Range 断点续传；**下载完成后先等待，不要在下载中刷机**。
- **完整下载地址、镜像与校验值清单见 [`docs/07-downloads.md`](docs/07-downloads.md)**（本仓库不镜像大文件，只提供官方链接与校验值）。

| 文件 | 大小 | 校验值 | 官方下载 |
|---|---|---|---|
| `KB2005_11_C33_OTA.zip` | 4,107,507,362 B | SHA1 `23c8b5ca8cb69cdbb889cc8684ac3e7dae569017` | [Google OTA](https://android.googleapis.com/packages/ota-api/package/23c8b5ca8cb69cdbb889cc8684ac3e7dae569017.zip) |
| `kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip` | 2,500,512,082 B | SHA256 `6eab822903e0d63a879b9ec2e15cf5f3d36a75cefa50b5f17ebd8623a6c729c7` | [kali.download](https://kali.download/nethunter-images/kali-2026.1/kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip) |
| `crDroidAndroid-12.1-20220728-kebab-v8.7.zip` | 1,559,526,151 B | SHA256 `a3d77a70e0a8bc3e172fb6bb0f799e33c9d6c7dc36b6ca04de8d3999462bb541` | [SourceForge](https://sourceforge.net/projects/crdroid/files/kebab/8.x/crDroidAndroid-12.1-20220728-kebab-v8.7.zip/download) |

### 阶段 B — 底层 OOS 11 + 解锁 BL
1. 进 9008/EDL，用 **MSM Download Tool** 刷 `kebab_15_O.12_210201.ops`（O2 OOS 11）。
2. MSM 会把 BL 重锁，`fastboot flashing get_unlock_ability` 变 `0`，开发者选项 OEM 开关变灰。
3. 修补 OPS 中 `config` 分区（512 KB 全零 → 解锁标志），同步重算 XML 中的 SHA256 与 `md5sum_pack.md5`，再次 MSM 线刷（脚本见 `scripts/patch_ops_config.py` 与 `docs/01`）。
4. `get_unlock_ability` 恢复为 `1` → `fastboot flashing unlock` → **由用户在手机上手动按音量键确认解锁**。

### 阶段 C — crDroid 8.7
1. 从 crDroid ZIP 提取全部静态分区与动态分区镜像；**recovery 必须完整**（约 100 MB，20 MB 的是截断文件）。
2. Fastboot 刷静态分区 + `boot`、`dtbo`、`vbmeta`、`vbmeta_system`；`fastboot flashing unlock_critical`（若 Critical Partitions 拦截）。
3. `fastboot reboot fastbootd`（确认 `is-userspace: yes`）后刷动态分区：
   ```bash
   for p in system system_ext product vendor odm; do
     fastboot flash "${p}_a" "${p}.img"
   done
   ```
4. 若 `super` 元数据损坏：`fastboot wipe-super` 配合空 super 镜像重建（`scripts/build_super_empty.py`）。
5. 首启若提示 `Can't load Android system. Your data may be corrupt`，用户在 Recovery 中手动执行 **Factory data reset**，随后正常开机。

### 阶段 D — Magisk + NetHunter 官方内核 + chroot
1. 用 Magisk 30.7 修补 crDroid `boot.img` → `fastboot flash boot_a magisk_patched.img`。
2. 若 `su` 报 `Permission denied`，在 Magisk App 的 Superuser 中给 **Shell** 授权，`su -c id` 应返回 `uid=0(root) context=u:r:magisk:s0`。
3. 安装 Kali NetHunter 2026.1 full（Magisk 模块 + 4 个 App + chroot）。
4. NetHunter 安装脚本通过 AnyKernel3 刷入官方 `4.19.226-NetHunter` boot（**仅在 Fastboot/离线状态刷写，禁止开机态乱改 `/apex`、`/system`**）。先 `fastboot boot boot_ak3_nethunter.img` 临时引导验证成功，再 `fastboot flash boot_a` 持久化。
5. 打开 NetHunter App 完成初始化：Kernel Version 显示 `Linux kali 4.19.226-NetHunter ...`，BusyBox `1.36.1-nethunter`，Kali Chroot Manager Running。

> **易混淆点**：`uname -a` 开头的 `Linux kali` 是**主机名**，不是内核版本；真正内核是 `4.19.226-NetHunter`。

### 阶段 E — Monitor Mode 实测
```bash
# 1. 释放 wlan0
su -c 'cmd wifi set-wifi-enabled disabled; stop wpa_supplicant; killall wpa_supplicant'
# 2. 打开监控模式（con_mode=4，不是 iw set type monitor）
su -c 'echo 4 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; ip link set wlan0 up'
su -c 'iw dev'    # 应看到 type monitor
# 3. 被动抓包验证
su -c 'chroot /data/local/nhsystem/kali-arm64 /bin/bash -lc "export PATH=/usr/sbin:/usr/bin:/sbin:/bin; airodump-ng -c 1 -w /captures/monitortest wlan0"'
# 4. 恢复
su -c 'echo 0 > /sys/module/wlan/parameters/con_mode; ip link set wlan0 down; ip link set wlan0 up; svc wifi enable'
```
实测结果：18 秒内生成 `monitortest2-01.cap`（3,495 B / **90 个 802.11 帧**），识别 2 个 AP 与 1 个客户端。

---

## 4. 踩坑与根因速查表

| 现象 | 根因 | 正确做法 |
|---|---|---|
| `iw dev wlan0 set type monitor` → `-95`；`airmon-ng` 提示「NOT in monitor mode」 | QCA6390 / QCACLD3.0 由 NetHunter 内核补丁参数控制，不走 cfg80211 的 `change_interface` | 写 `/sys/module/wlan/parameters/con_mode = 4`（App 的 Monitor Mode 开关就是这个逻辑） |
| crDroid 反复「系统文件破坏无法开机」 | crDroid 8.7 基于 OOS 11 底层，设备当时是 OOS 12 C.33 | EDL + MSM 刷 OOS 11 底层；Fastboot 无法降级 Critical Partitions |
| MSM 报 `Unsupported Target H2`；BL 重锁、`get_unlock_ability=0` | O2 OPS 包与 H2 param 不匹配；MSM 刷完会重锁并关闭 OEM 解锁 | 修补 OPS `config` 分区并重算 XML SHA256，再刷一次后手动解锁 |
| crDroid 动态分区刷写报 `Partition not found` | 还在 Android fastboot，未进入 userspace fastbootd | `fastboot reboot fastbootd` 后再刷 `system/system_ext/product/vendor/odm` |
| `Can't load Android system. Your data may be corrupt` | 从 C.33 切到 crDroid 的用户数据不兼容 | Recovery 中手动 Factory data reset |
| Magisk `su Permission denied` | Magisk Superuser 未给 Shell 授权 | Magisk App → Superuser → Shell 授权 |
| 误判 `4.19.226-NetHunter` 与 crDroid 8.7 不兼容 | 仅凭 OOS 12 失败经历类推 | 先用 `fastboot boot` 临时引导验证，再持久化；**不要凭推断否定官方内核** |
| `uname -a` 显示 `Linux kali` 就以为系统已变 Kali | `kali` 是主机名 | 看 `4.19.226-NetHunter` 与 `/proc/config.gz`、`/sys/module/wlan/parameters/con_mode` |
| 开机态运行 AnyKernel3 后 `/apex`、`/system` 损坏 | 开机态覆盖了正在挂载的分区 | 只在 Fastboot/Recovery 刷 boot，刷完重启 |

---

## 5. 一键状态核验

设备连上 USB（已开启 USB 调试）后：

```bash
bash scripts/verify_device.sh
```

输出逐项 PASS/FAIL：adb 连接、内核 `4.19.226-NetHunter`、Magisk Root、NetHunter App 版本、chroot 就绪、BusyBox、`con_mode` 参数、`iw` 支持 monitor、Wi-Fi 状态。

---

## 6. 回滚与 rescuing

- **仅内核坏**：`fastboot flash boot_a <Magisk 修补的 crDroid boot>`，重新开机。
- **system 坏但底层 OOS 11 正常**：重刷 crDroid 静态 + 动态分区并检查 `super` 元数据。
- **BL 被重锁 / 9008 黑屏**：`docs/01`（OPS config 补丁）与 `docs/02`（MSM 线刷）。
- **完全恢复(Image 无法进入)**：用匹配的 OPS 包经 MSM 线刷回 OOS，再从头来。

---

## 7. 许可与免责

- 文档：CC BY-SA 4.0；脚本：MIT。
- 本教程不构成任何绕过他人设备安全机制或未经授权无线测试的指导。刷机有变砖风险，请自行备份（尤其是 `/data/local/nhsystem/kali-arm64` 的 chroot，约 11 GB）。
