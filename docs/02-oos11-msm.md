# 02 · OOS 11 底层、MSM 9008 与 `super` 元数据修复

## 1. 为什么必须回到 OOS 11 底层

crDroid 8.7（Android 12，2022-07-28 构建）基于 **OOS 11 固件**。在 OOS 12 C.33 底层上刷入 crDroid 8.7，会反复出现：

> 系统文件破坏无法开机，请安装正确的系统软件或联系售后。

Fastboot 下 BL 的 **Critical Partitions** 保护会拒绝降级 `xbl / abl / tz / hyp / dsp / bluetooth` 等关键分区，因此**无法在 Fastboot 完成底层降级**，必须经 EDL 9008 + MSM。

## 2. MSM 线刷要点（由用户操作）

1. 手机进入 9008/EDL（黑屏、PC 显示 Qualcomm HS-USB QDLoader 9008）。
2. MSM Download Tool 选择匹配的 OPS 包（本机验证：`kebab_15_O.12_210201.ops`，刷完为 `KB2000_21_210201`，Android 11）。
3. 刷完 MSM 会重锁 BL → 见 `docs/01` 修补 `config` 并重刷解锁。
4. 线刷完成后开机检查：`getprop ro.build.display.id`、`fastboot flashing get_unlock_ability`。

## 3. `super` 动态分区元数据损坏的修复

Virtual A/B 设备的 `super` 分区含 liblp geometry + 3 个元数据槽（主/备）。刷错镜像或中断后，Fastboot 会报 `Partition not found` 或 AVB 校验失败。

构造空 super sparse 镜像（参数化，默认适配 kebab 的 7 GiB super）：

```bash
python3 scripts/build_super_empty.py --total 0x1C0000000 --out super_empty.img
fastboot wipe-super super_empty.img
```

脚本关键常量（来自实战）：
- `BS = 4096`，`META = 65536`，`SLOTS = 3`，`GEOM_OFF = 4096`
- `PRI_META = GEOM_OFF + 2 * BS`（12288），`BAK_META = PRI_META + META * SLOTS`
- `FIRST_LOGICAL_SECTOR = 2048`（1 MiB），magic `0x616c4467`（geometry）、`0x414C5030`（metadata header）、`0xED26FF3A`（sparse header）
- `VIRTUAL_AB_DEVICE = 1`

> `fastboot wipe-super` 会清空动态分区表，属 **HARD GATE**，必须先由用户确认；执行后需要重新刷入全部动态分区。

## 4. recovery 截断坑

从 crDroid payload 提取 recovery 时，若得到约 20 MB 的文件，说明提取不完整；**完整的 kebab recovery 约 100,663,296 B**。用 `unpack_bootimg` / `payload_dumper` 重新提取并核对大小，否则 fastbootd 与恢复模式都可能异常。
