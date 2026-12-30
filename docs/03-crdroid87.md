# 03 · crDroid 8.7 全部分区刷写与首启

## 1. 前置条件
- BL 已解锁（`unlocked: yes`）
- 底层为 OOS 11（`KB2000_21_210201`）
- 安装包：`crDroidAndroid-12.1-20220728-kebab-v8.7.zip`，SHA256 `a3d77a70e0a8bc3e172fb6bb0f799e33c9d6c7dc36b6ca04de8d3999462bb541`

## 2. 提取镜像
从 ZIP 的 `payload.bin` 提取：`boot / dtbo / recovery / vbmeta / vbmeta_system / system / system_ext / product / vendor / odm`。
核对 recovery 完整（约 100,663,296 B，见 `docs/02`）。

## 3. 刷写顺序

```bash
# 静态分区（Android fastboot）
fastboot flash boot boot.img
fastboot flash dtbo dtbo.img
fastboot flash recovery recovery.img
fastboot flash vbmeta vbmeta.img
fastboot flash vbmeta_system vbmeta_system.img

# 进入 userspace fastbootd（必须确认 is-userspace: yes）
fastboot reboot fastbootd
fastboot getvar is-userspace

# 动态分区
for p in system system_ext product vendor odm; do
  fastboot flash "${p}_a" "${p}.img"
done
```

若出现 `Critical Partition not allowed to flash`，在用户确认后执行 `fastboot flashing unlock_critical`（手机端可能需再次确认）。
若出现 `Partition not found`，说明还在 Android fastboot 而非 fastbootd，或 `super` 元数据损坏（见 `docs/02`）。

## 4. 首启与 Factory data reset
```bash
fastboot reboot
```
从 OOS/C.33 切换过来时，首次启动很可能提示：

> Can't load Android system. Your data may be corrupt.

由用户在 Recovery 界面手动选择 **Factory data reset / Wipe data**，随后开机即可进入 crDroid 8.7（`SQ3A.220705.003.A1`）。
完成后确认槽位：`getprop ro.boot.slot_suffix` 应为 `_a`。

## 5. 校验
```bash
adb shell "getprop ro.build.display.id; getprop ro.build.version.release; getprop ro.boot.slot_suffix"
```
