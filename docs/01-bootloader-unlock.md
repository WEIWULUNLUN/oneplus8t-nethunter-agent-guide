# 01 · Bootloader 状态与 OPS `config` 解锁标志补丁

> **HARD GATE**：MSM 线刷与 `fastboot flashing unlock` 必须由用户本人操作/确认。Agent 只做文件准备、哈希校验与命令生成。

## 1. 检查当前 BL 状态

```bash
adb reboot bootloader
fastboot devices
fastboot flashing get_unlock_ability
fastboot getvar unlocked
```

| 结果 | 含义 |
|---|---|
| `get_unlock_ability: 1` + `unlocked: yes` | 已解锁，可跳过本节 |
| `get_unlock_ability: 0` | OEM 解锁能力被关闭（开发者选项 OEM 开关通常是灰色） |
| `unlocked: no` + ability=1 | 可直接 `fastboot flashing unlock`，**需用户在手机屏幕按音量键确认** |

## 2. 为什么 MSM 之后会重新上锁

MSM Download Tool 刷 OPS 包时，会同时刷写 `config` 分区（512 KB）。一加 OPS 的 `config.bin` 内含 FRP / OEM unlock 相关标志；MSM 线刷后常把 `get_unlock_ability` 清成 `0`，导致无法解锁 BL。

## 3. 修补 OPS `config` 分区（路线 A）

依赖：bkerler/edl 的 `opscrypto.py`（MIT，位于 `edlclient/Library/OnePlus/opscrypto.py`），它提供 OPS 的 `key_custom` / `calc_digest` 解密与摘要算法。

步骤：
1. 备份原始 `.ops` 文件；确认 OPS 包与目标批次 param 匹配（本机为 `H2`，用的是 O2 包 `kebab_15_O.12_210201.ops`，需先通过 Sahara 探测/替换对应 `param` 或直接走匹配的 OPS）。
2. 用 `opscrypto.py decrypt <foo.ops>` 提取 `config.bin` 与明文 XML，定位 `config.bin` 的 SHA256。
3. 生成 512 KB 全零（或按已验证镜像）解锁标志 `config_patched.bin`。
4. 运行 `scripts/patch_ops_config.py`：
   ```bash
   python3 scripts/patch_ops_config.py \
     --ops /path/to/kebab_15_O.12_210201.ops \
     --config /path/to/config_patched.bin \
     --backup /path/to/ops_backup.bin
   ```
   脚本做三件事并逐项断言：
   - 按偏移 `cfg_off` 写入新的 `config.bin`；
   - 用 `oc.calc_digest()` 计算新 SHA256，替换 XML 中旧摘要，再用 `oc.key_custom(..., True)` 重新加密并写回 XML 区域；
   - 同时更新 `md5sum_pack.md5`（按 OPS 内部清单记录）并读回校验。
5. 用户在 MSM Download Tool 中手动选择修补后的 `.ops` 线刷。
6. 刷完再次 `fastboot flashing get_unlock_ability` → 应为 `1`。
7. `fastboot flashing unlock` → **用户在手机屏幕手动确认**。

## 4. 关键偏移量（以 `kebab_15_O.12_210201.ops` 为例）

| 项 | 值 |
|---|---|
| `config.bin` 偏移 | `84118 * 0x200` |
| `config.bin` 长度 | `524288` (512 KiB) |
| XML 尾部头 | 文件末尾 `0x200` 字节，`[0x18:0x1c]` 为 `xmllen` |
| XML 密文偏移 | `filesize - 0x200 - (xmllen + xmlpad)`，`xmlpad = 0x200 - (xmllen % 0x200)` |

> 不同 OPS 包偏移可能不同；脚本会先校验备份与尾部头匹配， mismatch 立即中止，避免写坏包。

## 5. 失败处理

- `Unsupported Target H2` / `Unsupported Target O2`：OPS 包与设备 param 批次不匹配。先用 Sahara 探测 `param` 分区，选择匹配批次的 OPS，或在用户确认后按路线 A 调整 `param`。
- MSM 工具自动退出、COM 口变红：驱动/端口问题，需用户重装 Qualcomm HS-USB QDLoader 9008 驱动并重新插拔，Agent 不要反复重试线刷。
