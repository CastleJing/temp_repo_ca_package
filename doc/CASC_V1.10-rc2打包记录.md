# CASC_V1.10-rc2 打包记录

> 打包日期：2026-12-29  
> 产物目录：`/home/castle/Desktop/ca_mod_1100_trans/CAmod/out_CASC_V1.10-rc2`  
> 版本号：`CASC_V1.10-rc2`（由仓库根目录 `version.txt` 提供；Windows/Linux 打包时写入 `mods/ca/mod.yaml` 的 `Version` 字段，Android 构建时同步写入 APK `versionName` 与包内 mod 版本）  
> 引擎版本文件：`v1100_cs`  
> 文本基线：1.10.1 同步 + 评审文本修订提交 `ecace37e3`（幻像军团、蓝晶机甲、收割者与 ca51 简报）  
> 版本规范：正式版 `CASC_V1.10`；预发布版按 `CASC_V1.10-rc1`、`-rc2`……递增，不再使用 `CASC_V1.10.1` 补丁号。

## 本机产物清单

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10-rc2/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc2-x86.exe` | 227,536,470 B | `571533698694a94231de47386edc218d9d905048695add86a497a84cad8c1d4c` |
| `CombinedArms-CASC_V1.10-rc2-x86-winportable.zip` | 248,931,395 B | `16ed4bfb5ce85b089408e59ebe1851ca2ecc9be13ca3896c823ba07644e279cc` |
| `CombinedArms-CASC_V1.10-rc2-x64.exe` | 230,411,477 B | `90bc0d49391aa3a535a70a08e43366b063934c44468083f5e6a877a6c08663bc` |
| `CombinedArms-CASC_V1.10-rc2-x64-winportable.zip` | 252,270,172 B | `a368038aa72471f5fbd3a4ba9b6db6f5ad3e4018d0b1bda369786ff59d57a229` |
| `CombinedArms-CASC_V1.10-rc2-x86_64.AppImage` | 239,999,480 B | `5c1ec81d75d28df289b03e3b7b11d5bb5403d40b4aaf56d9b77f28bdd55bb686` |

同目录包含 `SHA256SUMS.txt`。

Android（`v1100_android` 分支构建，产物在 `out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc2-android-arm64.apk` | 248,473,453 B | `d9fb6ec8f9c6d99db5d7e8ad27a46bf01da3b0fedcc75ab6eb6f8fca7455416e` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10-rc2`，`versionCode=12`，`minSdk=24`，`targetSdk=36`，`arm64-v8a`，debug 签名。

macOS（离线合成的备用包，因 GitHub macOS hosted runner 持续排队未能在 CI 产出）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc2.dmg` | 287,729,495 B | `bbc20666e8e024ddd01a109e40866ee64981a85443a7e3d4dbc945472fb2acda` |

该包以之前成功构建的 `CASC_V1.10.dmg` 为基础，替换 `.app` 内的引擎与 mod 程序集（x86_64/arm64 两套托管程序集均重新编译）、当前 `mods/` 数据，并更新版本号后重新合成 HFS+ 卷与 UDZO DMG。没有在 macOS 实机上挂载或启动验证。

## 本版内容

- 1.10.1 主线/合作战役文本与语言更新，含 ca53 尤里代词修正。
- 移除误加的 `CDRN` `KillsSelf` 规则，恢复与官方 1.10 的联机同步一致性。
- 直连服务器对话框端口标签与两行布局修复。
- 虫洞充能状态文案：`待启用` / `启用中`。
- 评审文本修订：幻像军团、蓝晶机甲升级、收割者-17 阵营说明、ca51 出谷漫记简报（主线/合作同步）。
- 评审包内旧版本号、旧 `CDRN KillsSelf` 与 ca53 旧“她”未采用。

## 构建命令

```bash
cd /home/castle/Desktop/ca_mod_1100_trans/CAmod
export DOTNET_CLI_HOME=/tmp/ca-dotnet-home
export DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_NOLOGO=1
mkdir -p out_CASC_V1.10-rc2
./packaging/package-all.sh CASC_V1.10-rc2 "$(pwd)/out_CASC_V1.10-rc2"
```

Android：切到 `v1100_android` 后运行 `sh CA.Android/build-apk.sh`，构建脚本从 `version.txt` 读取版本。

## 校验结果

| 校验项 | 结果 |
|---|---|
| 两个 `winportable.zip` 完整性（`unzip -t`） | 通过 |
| 5 个 Windows/Linux 包内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10-rc2` |
| 包内 `VERSION` | `v1100_cs` |
| 包内 ca53 主线/合作简报 | 已确认使用“他” |
| CDRN 规则 | 已确认 `cdrn` 不再包含额外 `KillsSelf` |
| 虫洞充能状态文案 | 已确认“待启用”/“启用中”已写入包内 zh 语言文件 |
| 评审文本 | 已确认幻像军团、蓝晶机甲升级、收割者说明、ca51 简报进入包内 |
| 包内直连服务器对话框 | 已确认端口标签使用 `Chrome-MPDriectConnect-Port`，两行布局 |
| AppImage 内 `SDL2.so` | 与 `native/linux-x64/SDL2.so` 一致 |
| Android APK 元数据 | `versionCode=12`，`versionName=CASC_V1.10-rc2`，`arm64-v8a` |
| Android APK 签名 | `apksigner` v2/v3 校验通过 |
| Android APK 内 `mods/ca/mod.yaml` | `CASC_V1.10-rc2`，包含评审文本修订 |
| macOS DMG 文件系统与压缩容器 | `fsck.hfsplus -n` 通过；`7z t` 通过；解包全量 9481 个文件与组装目录逐文件哈希一致 |
| macOS DMG 版本与内容 | `Info.plist`、`mods/ca/mod.yaml` 均为 `CASC_V1.10-rc2`；ca53 代词、CDRN 规则、直连对话界面、虫洞充能文案及评审文本均已进入包内 |

## 说明

- Windows 构建时的既有 NSIS 警告：`unknown variable/constant "{DISCORD_APP_ID}"`，不影响安装包生成。
- Linux AppImage 构建时有 AppImage 工具的文件权限提示，AppImage 仍成功生成。
- 本次环境没有 Xvfb/模拟器/真机，未做 AppImage 启动冒烟和 Android 真机启动验证。
- macOS DMG 未在 macOS 实机挂载和启动验证；GitHub Actions 的 macOS hosted runner 因容量不足排队 15 分钟后被取消，临时 workflow 已增加可选 `runner` 参数（可在 `macos-15-intel`、`macos-26-intel`、`macos-15`、`macos-26` 之间切换）。
- `out_CASC_V1.10-rc2/`、`out_android/` 均不纳入 Git。
