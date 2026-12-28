# CASC_V1.10-rc1 打包记录

> 打包日期：2026-12-28  
> 产物目录：`/home/castle/Desktop/ca_mod_1100_trans/CAmod/out_CASC_V1.10-rc1`  
> 版本号：`CASC_V1.10-rc1`（由仓库根目录 `version.txt` 提供；Windows/Linux 打包时写入 `mods/ca/mod.yaml` 的 `Version` 字段，Android 构建时同步写入 APK 的 `versionName` 与引擎 zip 内 mod 版本引用）  
> 引擎版本文件：`v1100_cs`  
> 文本基线：`v1100_cs` 提交 `3e40a7542`（1.10.1 文本同步、ca53 用户代词修正）  
> 版本规范：正式版 `CASC_V1.10`；预发布版按 `CASC_V1.10-rc1`、`-rc2`……递增，不再使用 `CASC_V1.10.1` 补丁号。

## 本机产物清单

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10-rc1/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc1-x86.exe` | 227,536,143 B | `4176cb5872f991059caba25989b3d5e1a8021fd89e7d1634cbda23417ba6fa0d` |
| `CombinedArms-CASC_V1.10-rc1-x86-winportable.zip` | 249,444,968 B | `0bb0c263d384e6cf1b073b447e8dfba8cf9aab9b3e65cc2a2ca6006cb563dc08` |
| `CombinedArms-CASC_V1.10-rc1-x64.exe` | 230,411,170 B | `41809e432a6686161b314244b366af0792c867490e210b07682023e2d1df881f` |
| `CombinedArms-CASC_V1.10-rc1-x64-winportable.zip` | 252,860,860 B | `e0bb42519d32977f026154150ddc80beb8694b6f5850f8d2cb650f9e4568bf22` |
| `CombinedArms-CASC_V1.10-rc1-x86_64.AppImage` | 239,999,480 B | `3b71a645e9c7ee1c99a2b1fb11affc71e01af56a2f1af55036a75a82c4cd8e74` |

同目录包含 `SHA256SUMS.txt`。

Android（`v1100_android` 分支构建，产物在 `out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc1-android-arm64.apk` | 248,473,453 B | `6a232fbcb77743107cdfc43155b495d96cc348d6fe72ad8f49f035f2ee21b8e5` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10-rc1`，`versionCode=11`，`minSdk=24`，`targetSdk=36`，`arm64-v8a`，debug 签名。

## 构建命令

Windows + Linux（Linux 环境）：

```bash
cd /home/castle/Desktop/ca_mod_1100_trans/CAmod
export DOTNET_CLI_HOME=/tmp/ca-dotnet-home
export DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_NOLOGO=1
mkdir -p out_CASC_V1.10-rc1
./packaging/package-all.sh CASC_V1.10-rc1 "$(pwd)/out_CASC_V1.10-rc1"
```

Windows 构建用 workspace 本地 Wine 前缀，并用 `bwrap` 绑定 `/run/user/1000`；Linux 使用 `APPIMAGE_EXTRACT_AND_RUN=1`。Android 构建会读取 `version.txt`，并写入 APK 与包内 mod 版本。

## 校验结果

| 校验项 | 结果 |
|---|---|
| 两个 `winportable.zip` 完整性（`unzip -t`） | 通过 |
| 5 个 Windows/Linux 包内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10-rc1` |
| 包内 `VERSION` | `v1100_cs` |
| 包内 ca53 主线/合作简报 | 已确认使用“他”，不再出现误写“她” |
| CDRN 规则 | 已确认 `cdrn` 不再包含额外 `KillsSelf` |
| 虫洞充能状态文案 | 已确认“待启用”/“启用中”已写入包内 zh 语言文件 |
| 百科／单位文案 | 已更新 `Actor-MNLY-Attributes`、`Actor-encyclopedia.buffs.hotu-Strengths`、`Actor-encyclopedia.buffs.defensematrix-Strengths` |
| 包内直连服务器对话框 | 已确认端口标签使用 `Chrome-MPDriectConnect-Port`，并改为地址/端口两行布局 |
| AppImage 内 `SDL2.so` | SHA256 `ee3ccdd9b5fead3ea6b55622df02b962ef7f0afd6dc193139e5b9c088f56a43f`，与 `native/linux-x64/SDL2.so` 一致 |
| Android APK 元数据 | `versionCode=11`，`versionName=CASC_V1.10-rc1`，`arm64-v8a` |
| Android APK 签名 | `apksigner` v2/v3 校验通过 |
| Android APK 内 `mods/ca/mod.yaml` | `CASC_V1.10-rc1`，包含 1.10.1 文本、ca53 代词修正及 Android 队伍操作栏文案 |

## 说明

- Windows 构建时的既有 NSIS 警告：`unknown variable/constant "{DISCORD_APP_ID}"`，不影响安装包生成。
- Linux AppImage 构建时有 AppImage 工具的文件权限提示，AppImage 仍成功生成。
- 本次环境没有 Xvfb/模拟器/真机，未做 AppImage 启动冒烟和 Android 真机启动验证。
- `out_CASC_V1.10-rc1/`、`out_android/` 均不纳入 Git。
