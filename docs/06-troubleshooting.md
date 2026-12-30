# 06 · 排错清单与恢复路线

## 1. 现象 → 根因 → 处理

| 现象 | 根因 | 处理 |
|---|---|---|
| 「系统文件破坏无法开机，请安装正确的系统软件或联系售后」反复出现 | crDroid 8.7 需要 OOS 11 底层，设备为 OOS 12 C.33；Critical Partitions 阻止 Fastboot 降级 | EDL 9008 + 匹配 OOS 11 OPS 线刷（`docs/02`），再刷 crDroid |
| `Unsupported Target H2` / O2 包不匹配 | OPS 与设备 `param` 批次不一致 | 用 Sahara 探测 `param`，选匹配包或按路线 A 调整（用户确认） |
| `fastboot flashing get_unlock_ability=0`、OEM 开关灰 | MSM 线刷重锁 BL 并清标志 | 修补 OPS `config` 分区 + 重算 XML SHA256 / `md5sum_pack.md5` 再 MSM 刷（`docs/01`） |
| 动态分区 `Partition not found` | 未进入 `fastbootd`，或 `super` 元数据损坏 | `fastboot reboot fastbootd` 确认 `is-userspace: yes`；必要时 `wipe-super`（`docs/02`） |
| `Can't load Android system. Your data may be corrupt` | 跨系统用户数据不兼容 | Recovery 中手动 Factory data reset |
| `Critical Partition not allowed to flash` | BL 未解锁 critical 分区 | 用户确认后 `fastboot flashing unlock_critical` |
| `su: Permission denied` | Magisk 未给 Shell 授权 | Magisk App → Superuser → Shell 授权 |
| `iw dev wlan0 set type monitor` → `-95`；`airmon-ng` 降级 | QCA6390 走 `con_mode` 而非 cfg80211 | `echo 4 > /sys/module/wlan/parameters/con_mode`（`docs/05`） |
| `airodump-ng` 生成 0 字节 `.cap` | 输出被 `head` 截断导致 SIGPIPE | 用 `timeout N` 而非 `head` 管道，让进程自然退出 |
| 开机态 AnyKernel3 后 `/apex`、`/system` 损坏 | 覆盖了已挂载分区 | 只在 Fastboot/Recovery 离线刷 boot；恢复需重刷 boot 与相应系统分区 |
| 误以为 `Linux kali` 就是 NetHunter 内核 | 混淆主机名与内核版本 | 核对 `4.19.226-NetHunter` 与 `/sys/module/wlan/parameters/con_mode` |
| USB 断开、设备黑屏、PC 显示无法识别设备 | 设备在重启或已进 9008 | 不反复重试，先看设备管理器是否 COM 口 9008，由用户确认端口与驱动 |

## 2. 备份与恢复原则

- **chroot 约 11 GB**，刷机前务必在 PC 上打包备份 `/data/local/nhsystem/kali-arm64`（本实战保留了双备份）。
- 保留每份关键镜像的本地副本与 SHA256：OOS OPS、crDroid 全部分区、Magisk 修补 boot、官方 `boot_ak3_nethunter.img`、可回退的 `magisk_patched_crdroid87.img`。
- OPS 文件打补丁前先备份原始包（如 `ops_patch_backup.bin`），保证可回滚。
- **只坏内核**：`fastboot flash boot_a <可用 boot>` 即可回到系统，无需重刷全部分区。
- **完全救砖**：用匹配批次的 OPS 经 MSM 线刷回官方 OOS，再从 `docs/01` 重来。

## 3. 给 Agent 的排错纪律

1. 先只读检测（`scripts/verify_device.sh`），不做假设性刷写。
2. 一次只改一个变量，改完立即回读断言。
3. 遇到 HARD GATE 立刻停下并给出精确命令，等待用户确认或操作。
4. 不要把 OOS 12 上的失败结论外推到 crDroid 8.7 / `4.19.226-NetHunter`；先 `fastboot boot` 临时引导验证。
