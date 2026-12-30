# 04 · Magisk 30.7、NetHunter 官方内核与 Kali chroot

## 1. Magisk Root
1. 用 Magisk 30.7 修补 crDroid `boot.img`（Magisk App → 安装 → 选择并修补一个文件），得到 `magisk_patched.img`。
2. 在 Fastboot 刷入对应槽位：
   ```bash
   fastboot flash boot_a magisk_patched.img
   fastboot reboot
   ```
3. 若 `su -c id` 返回 `Permission denied`：Magisk App → Superuser → 给 **Shell** 授权。
4. 成功标志：`uid=0(root) gid=0(root) context=u:r:magisk:s0`。

## 2. 安装 Kali NetHunter 2026.1 full
- 安装包：`kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip`，SHA256 `6eab822903e0d63a879b9ec2e15cf5f3d36a75cefa50b5f17ebd8623a6c729c7`。
- 以 Magisk 模块方式安装（Magisk App → 模块 → 从本地安装，或 `magisk --install-module`）。
- 模块 1.4.0 + 4 个 App（NetHunter / KeX / Store / Store Privileged）+ chroot `/data/local/nhsystem/kali-arm64`（Kali 2026.1 full，含 aircrack-ng、kismet、nmap）。

## 3. 官方 `4.19.226-NetHunter` 内核（关键）

NetHunter 安装脚本会通过 AnyKernel3 刷入官方 `4.19.226-NetHunter` boot（内核编译者 `flypatriot@kali`）。

**必须遵守的规则**：
- **禁止在 Android 开机态运行 AnyKernel3 刷写**，会破坏正在挂载的 `/apex`、`/system`，导致无法开机。
- 想保留 Magisk ramdisk 时，可离线合成：`scripts/build_nh_boot.py <magisk_patched_boot.img> <Image.gz-dtb or kernel-nethunter.zip> <out.img>`，脚本会做 Magisk 兼容 hexpatch `skp_initramfs` → `want_initramfs` 并保留原 ramdisk/cmdline/dtb。
- **务必先临时引导验证再持久化**：
  ```bash
  fastboot boot boot_ak3_nethunter.img
  # 开机后核对：uname -r、Magisk、NetHunter App、Wi-Fi
  fastboot flash boot_a boot_ak3_nethunter.img
  ```
- **不要凭其他 ROM 的失败经历否定官方内核**。本次曾误判 `4.19.226-NetHunter` 与 crDroid 8.7 不兼容，实际 `fastboot boot` 一次成功。

## 4. 内核真伪核对
```bash
adb shell "uname -a; zcat /proc/config.gz | grep -E 'CONFIG_NL80211_TESTMODE|CONFIG_PACKET'; cat /sys/module/wlan/parameters/con_mode"
```
- `Linux kali` 是**主机名**，不是内核；真正内核是 `4.19.226-NetHunter`。
- `CONFIG_NL80211_TESTMODE=y`、`CONFIG_PACKET=y` 与 `/sys/module/wlan/parameters/con_mode` 存在，说明 NetHunter 补丁内核生效。

## 5. NetHunter App 初始化
打开 `com.offsec.nethunter`（2026.1 / 2026030300），按提示完成初始化。预期状态：
- Kernel Version：`Linux kali 4.19.226-NetHunter #1 SMP PREEMPT Fri Mar 25 18:25:36 MSK 2022 aarch64`
- BusyBox：`1.36.1-nethunter`
- Root：`30.7:MAGISKSU`
- Kali Chroot Manager：Running（proc/sys/dev/dev/pts/system/sdcard 挂载成功）
- HID/CAN 提示需在 USB Arsenal / CARsenal 中启用，属正常提示，不是故障。

## 6. 官方 APK 的中文化事实
官方 App 源码 `res/` 下无 `values-zh`；APK 内的 `zh-rCN` 141 条仅为 AndroidX / Google Play 服务通用文案，NetHunter 自身界面文案无中文。系统语言改中文不会汉化 App。第三方汉化版（如 `littlepe/Kali-NetHunter-App_CN`）版本旧且需重签名，与 root 权限结合有供应链风险，不建议替换。
