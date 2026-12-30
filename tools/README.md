# tools/ — 实战工具脚本存档

本目录保存本次一加 8T（kebab）刷机与排错过程中实际使用过的辅助脚本，已全部脱敏（原硬编码路径改为环境变量或命令行参数）。

> 通用、可复用的成品脚本在 `../scripts/`；本目录是实战原始工具存档，便于复现与二次开发。

| 文件 | 用途 | 用法 / 注意事项 |
|---|---|---|
| `opscrypto.py` | OPS 包解密/加密与 SHA256 摘要（B.Kerler，MIT，来自 `bkerler/edl`） | `scripts/patch_ops_config.py` 的依赖；也可独立 `python3 opscrypto.py --help` |
| `patch_ops_config_original.py` | 本次实际修补 OPS `config` 分区的原始脚本（`kebab_15_O.12_210201.ops`） | 环境变量 `OPS_PATH` / `CONFIG_PATCHED` / `BACKUP_PATH`；通用参数化版见 `../scripts/patch_ops_config.py` |
| `sahara_probe.py` | 9008/Sahara 串口探测，识别 HELLO/DATA 等包 | `python3 sahara_probe.py COM75`（端口按设备管理器实际填写） |
| `download_range_direct.py` | HTTP Range 多线程直连下载 + 断点续传 + 进度输出 | `python3 download_range_direct.py <out> <size> <url> [referer]` |
| `range_resume.py` | 带本地代理的 Range 分段续传（限时运行，可反复续传） | 参数 `<path> <url> <size> <start>`；代理地址与 `PROGRESS_LOG` 按本机调整 |
| `verify_fix_range.py` | 逐段比对远端与本地文件并修复损坏块，末尾计算 CRC32 | 参数 `<path> <url> <start> <end>`；末尾 CRC32 期望值仅适用于当时那份 crDroid `payload.bin` |
| `proxy_relay.py` | 临时 TCP 转发（`0.0.0.0:7891 -> 127.0.0.1:7890`），用于手机侧代理访问 | 仅在需要局域网代理时运行 |
| `flash_cn.py` | 在 `fastbootd` 中重建并刷入 CN 动态分区（含 `delete-logical-partition`） | **HARD GATE**：设置 `FASTBOOT`、`IMG_DIR` 后再运行；会删逻辑分区 |
| `flash_cn_static.py` | 刷入 CN 静态分区并汇总 OK/DENIED（用于观察 Critical Partitions 拦截） | **HARD GATE**：末尾含 `fastboot -w`，会清空数据 |
| `restore_c33_b.py` | 本次实际将 C.33 原版恢复到 b 槽的脚本（含 `wipe-super` + 15 个动态分区） | **HARD GATE**：设置 `FASTBOOT` / `C33_ROOT` / `IMG_DIR` / `STATIC_IMG_DIR` / `SUPER_EMPTY` 后再运行 |

## 许可
- `opscrypto.py`：MIT（B.Kerler / bkerler/edl）
- 其余脚本：MIT；由本次实战整理，仅供自有设备维护与授权研究使用。

## 安全提示
带 **HARD GATE** 标记的脚本包含擦除或关键分区写入，**不要交给 Agent 自动执行**；先阅读脚本、核对路径、手动确认。
