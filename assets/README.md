# assets/ — 关键小文件样本与驱动

| 文件 | 大小 | 说明 |
|---|---|---|
| `config_patched.bin` | 512 KiB | 本次修补 OPS 包写入的 `config` 分区镜像（解锁相关标志，全零填充） |
| `ops_patch_backup.bin` | 631 KiB | 打补丁前的 OPS 原始 `config` + XML 尾部头 + 加密 XML 备份（含偏移信息） |
| `super_empty_kebab.img` | 33 KiB | 本次生成的 kebab 空 `super` sparse 镜像（geometry + 3 元数据槽），可直接用于 `fastboot wipe-super` |
| `captures/monitortest2-01.cap` | 3,495 B | Monitor Mode 实测抓包证据：90 个 802.11 帧、2 个 AP、1 个客户端（MAC 已脱敏，见 `docs/05`） |
| `qc-driver/` | ~17 MB | Qualcomm HS-USB QDLoader 9008 / ADB / 串口驱动 INF/CAT，用于 Windows 进 EDL 识别 COM 口 |

## 未上传的大文件（GitHub 单文件 100 MB 限制 / 第三方发行许可）

以下文件保留官方来源与校验值，不随仓库分发，请按 `README.md` 第 3 节自行下载并核对：

- `KB2005_11_C33_OTA.zip`（4.1 GB，SHA1 `23c8b5ca8cb69cdbb889cc8684ac3e7dae569017`）
- `kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip`（2.5 GB，SHA256 `6eab8229...729c7`）
- `crDroidAndroid-12.1-20220728-kebab-v8.7.zip`（1.56 GB，SHA256 `a3d77a70...2bb541`）
- MSM OPS 包 `kebab_15_O.12_210201.ops`、各分区镜像、Kali chroot 备份（11.5 GB）

关键 boot 镜像（`boot_ak3_nethunter.img` 等约 96 MiB）、Magisk APK、NetHunter App APK、TWRP 与 platform-tools 可按需要另外发布到 GitHub Releases。
