# 07 — 官方下载地址与校验值清单

> 本仓库**不镜像 GB 级 ROM / OTA / chroot 与第三方 ROM**，只托管脚本、驱动和关键小样本（`tools/`、`assets/`）。
> 所有大文件按下列官方地址自行获取，**下载后务必校验 SHA256 / SHA1**，校验通过再动手刷机。
> 链接可达性于 2026-12-30 实测；`000` 表示当前网络无法直连（需代理或换源），非文件失效。

---

## 1. 核心大文件（三大件 + 底层）

| 文件 | 大小 | 校验值 | 官方下载地址 | 状态 |
|---|---|---|---|---|
| `KB2005_11_C33_OTA.zip`（OOS 12.1 C.33 全量 OTA） | 4,107,507,362 B | SHA1 `23c8b5ca8cb69cdbb889cc8684ac3e7dae569017` | https://android.googleapis.com/packages/ota-api/package/23c8b5ca8cb69cdbb889cc8684ac3e7dae569017.zip | 需代理（Google OTA 直链） |
| `kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip` | 2,500,512,082 B | SHA256 `6eab822903e0d63a879b9ec2e15cf5f3d36a75cefa50b5f17ebd8623a6c729c7` | https://kali.download/nethunter-images/kali-2026.1/kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip | 206 可用；官方校验清单 https://kali.download/nethunter-images/kali-2026.1/SHA256SUMS |
| `crDroidAndroid-12.1-20220728-kebab-v8.7.zip` | 1,559,526,151 B | SHA256 `a3d77a70e0a8bc3e172fb6bb0f799e33c9d6c7dc36b6ca04de8d3999462bb541` | https://sourceforge.net/projects/crdroid/files/kebab/8.x/crDroidAndroid-12.1-20220728-kebab-v8.7.zip/download | 206 可用；安装说明 https://crdroid.net/kebab/8/install |
| `kebab_15_O.12_210201.ops`（OOS 11 / O2 MSM 线刷包） | — | 以包内 `md5sum_pack.md5` 为准 | https://download.h2os.com/OnePlus8T/Color/OP8T_ops.zip | 需代理或用一加官方 MSM 工具内置下载；见 `docs/01`、`docs/02` |

补充：
- NetHunter 2026.4 全量包（同一内核，未用于本教程的 chroot 构建）：https://kali.download/nethunter-images/current/kali-nethunter-2026.4-oneplus8-oos-twelve-full.zip
- Kali 官方镜像索引：https://www.kali.org/get-kali/#kali-mobile 、https://images.kali.org/nethunter/ 、https://nethunter.kali.org/images.html
- 国内 Kali 镜像入口（目录同步情况请以站点实际列表为准）：https://mirrors.tuna.tsinghua.edu.cn/kali/ 、https://mirrors.ustc.edu.cn/kali/ 、https://mirrors.aliyun.com/kali/
- crDroid 完整 recovery（约 100 MB，**20 MB 的是截断文件**）：https://sourceforge.net/projects/crdroid/files/kebab/8.x/recovery/recovery.img/download
- 空 `super` 镜像备选：https://sourceforge.net/projects/crdroid10/files/super_empty.img/download （本仓库已内置 `assets/super_empty_kebab.img`）

---

## 2. 从上述包内提取的文件（无独立官方直链）

| 文件 | 大小 | SHA256 | 来源与提取方式 |
|---|---|---|---|
| `kernel-nethunter.zip`（官方 `4.19.226-NetHunter` AnyKernel3） | 29,602,168 B | `6022097d75f7690c5e316cd6b7f4d1d589c005ff27da3ff06210e3a5854b717c` | 位于 2026.1 full 包内；`Image.gz-dtb` SHA256 `e38735694b0f1836e2474ed7cfe85a97fa943214358fe6063f18bbe3175ef7aa` |
| `kernel-nethunter-2026.4.zip` | 38,324,742 B | `44ddd07d6489b43311bbcd3ae0543d9ac12e6f88fdad9f2735887b7b3f22c515` | 位于 2026.4 full 包内；`Image.gz-dtb` 与 2026.1 **完全一致**（同上 `e3873569...`） |
| `NetHunter-2026.1.apk`（App `2026.1 / 2026030300`） | 25,802,868 B | `2ad1a43c142f91a2cc6412f1b81c446f5e8ee94966fa22b50d9fe847e285fc72` | 位于 2026.1 full 包内；另见 NetHunter Store https://kalilinux.gitlab.io/nethunter/store/nethunter-store-website/packages/com.offsec.nethunter |
| `kernel-nethunter-oneplus8-all-eleven.zip`（旧 OOS 11 内核，历史记录） | 25,976,255 B | `874212582c20b6811eba195cfb4c7044b0ad1656fb8ee440f9e4f3ebeda7a973` | `Image.gz-dtb` SHA256 `b7ab5da7...`；**不推荐用于 crDroid 8.7**，仅作排错对照；官方内核入口 https://gitlab.com/kalilinux/nethunter/build-scripts/kali-nethunter-kernels |

---

## 3. 本地派生镜像（由官方文件生成，无直链）

| 文件 | 大小 | SHA256 | 生成方式 |
|---|---|---|---|
| `boot_ak3_nethunter.img` | 100,663,296 B | `7d52d112eaf95ed6d8a0ee473e361ef697901291e08483b64ace9f29ff89be38` | 用 `kernel-nethunter.zip`（AnyKernel3）的 `Image.gz-dtb` + `ramdisk-patch` 与 crDroid `boot.img` 合成，参考 `scripts/build_nh_boot.py`；先 `fastboot boot` 临时引导验证，再 `fastboot flash boot_a` |
| `magisk_patched_crdroid87.img` | 100,663,296 B | `e750caf56dae002500514b0b9594117c99f4594aa9fe355e783215f13f9d2387` | Magisk 30.7 App 修补 crDroid 8.7 `boot.img` 生成；用于内核异常时回滚 |

> 派生镜像与具体 boot 源、Magisk 版本相关，**请按上述方式本地重新生成**，不要直接套用他人镜像。

---

## 4. 工具与驱动

| 文件 / 工具 | 大小 | SHA256（本次实测快照） | 下载地址 | 状态 |
|---|---|---|---|---|
| `Magisk-v30.7.apk` | 11,613,864 B | `e0d32d2123532860f97123d927b1bb86c4e08e6fd8a48bfc6b5bee0afae9ebd5` | https://github.com/topjohnwu/Magisk/releases/download/v30.7/Magisk-v30.7.apk | 206 可用 |
| `twrp-3.7.0_11-0-kebab.img` | 92,004,352 B | `3630687b9dd777a198f34e5f7f417bbdb5ef4c0c79b7a1dd4b768dffa6f875bb` | https://dl.twrp.me/kebab/twrp-3.7.0_11-0-kebab.img （官方校验 https://dl.twrp.me/kebab/twrp-3.7.0_11-0-kebab.img.sha256 ） | 206 可用 |
| `platform-tools`（Windows，含 adb/fastboot） | 8,188,601 B（快照） | `89d108360a3bf2924d3bea837239edaccc22fd6ff5befd3787c4348a9fe4f09d`（快照） | https://dl.google.com/android/repository/platform-tools-latest-windows.zip | 206 可用；官方持续更新，校验值以当前下载为准 |
| `payload-dumper-go` 2.1.0（Windows） | 8,496,640 B（解压后 exe） | `da8b387b0685cbbcd72979bcd17162edcdcde26508cf0025e86ee632cf6b1870` | https://github.com/ssut/payload-dumper-go/releases/download/2.1.0/payload-dumper-go_2.1.0_windows_amd64.tar.gz （校验清单 https://github.com/ssut/payload-dumper-go/releases/download/2.1.0/payload-dumper-go_sha256checksums.txt ） | 206 可用；用于从 OTA `payload.bin` 提取分区镜像 |
| Qualcomm HS-USB / 9008 驱动 | — | — | **本仓库已内置**：`assets/qc-driver/`（Windows INF/驱动集合）；微软官方 `qud.win.1.1`：https://www.microsoft.com/en-us/download/details.aspx?id=47932 | 本地已托管 + 官方备选 |
| `bkerler/edl`（含 `opscrypto.py`、EDL/QDL 工具） | — | — | https://github.com/bkerler/edl （`opscrypto.py` 原件 https://github.com/bkerler/edl/blob/main/edlclient/Library/OnePlus/opscrypto.py ） | 本仓库 `tools/opscrypto.py` 已存档 |
| Qualcomm 官方 `qdl` | — | — | https://github.com/qualcomm/qdl/releases | 推荐替代来源不明的 EDL EXE |
| MSM Download Tool / OPS 解锁参考 | — | — | https://github.com/ElementMo/OnePlus7Pro-TMO-Unlock （OPS `config` 补丁原理）、https://github.com/xiofee/op8t_ops_extract | 原理参考，按机型自行适配 |

> `fastpwn.exe` 等社区 EDL 辅助程序来源未核验，本教程不提供镜像直链；请改用 `bkerler/edl` 或 Qualcomm 官方 `qdl`。

---

## 5. Agent / 终端一键下载并校验示例

```bash
# 1) Kali NetHunter 2026.1 full + 官方校验清单
curl -fL -o kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip \
  https://kali.download/nethunter-images/kali-2026.1/kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip
echo "6eab822903e0d63a879b9ec2e15cf5f3d36a75cefa50b5f17ebd8623a6c729c7  kali-nethunter-2026.1-oneplus8-oos-twelve-full.zip" | sha256sum -c -

# 2) crDroid 8.7
curl -fL -o crDroidAndroid-12.1-20220728-kebab-v8.7.zip \
  https://sourceforge.net/projects/crdroid/files/kebab/8.x/crDroidAndroid-12.1-20220728-kebab-v8.7.zip/download
echo "a3d77a70e0a8bc3e172fb6bb0f799e33c9d6c7dc36b6ca04de8d3999462bb541  crDroidAndroid-12.1-20220728-kebab-v8.7.zip" | sha256sum -c -

# 3) Magisk 30.7 / TWRP / platform-tools / payload-dumper-go
curl -fL -O https://github.com/topjohnwu/Magisk/releases/download/v30.7/Magisk-v30.7.apk
curl -fL -O https://dl.twrp.me/kebab/twrp-3.7.0_11-0-kebab.img
curl -fL -O https://dl.google.com/android/repository/platform-tools-latest-windows.zip
curl -fL -O https://github.com/ssut/payload-dumper-go/releases/download/2.1.0/payload-dumper-go_2.1.0_windows_amd64.tar.gz
```

国内网络下载大文件建议使用 `aria2c -x 8 -s 8` 或 `tools/download_range_direct.py` / `tools/range_resume.py` 断点续传；
**下载完成并校验通过后再开始刷机**。

---

## 6. 许可说明

- 本仓库自身内容：文档 CC BY-SA 4.0，脚本 MIT。
- 第三方 ROM / OTA / NetHunter / Magisk / TWRP 均保留各自原作者许可与版权，本教程仅提供官方下载地址与校验值，不二次分发其二进制文件。
