# CASC_V1.10.1 打包记录

> 打包日期：2026-12-28  
> 产物目录：`/home/castle/Desktop/ca_mod_1100_trans/CAmod/out_CASC_V1.10.1`  
> 版本号：`CASC_V1.10.1`（Windows/Linux 打包时写入 `mods/ca/mod.yaml` 的 `Version` 字段；Android 支线源码同步更新为同一版本）  
> 引擎版本文件：`v1100_cs`  
> 文本基线：`v1100_cs` 提交 `500a258cc`（1.10.1 主线/合作战役文本与语言同步）

## 本机产物清单

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10.1/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10.1-x86.exe` | 227,544,587 B | `ebbf80a3bb0f2e8c489e0e7919a05e6a5fbb0aaebe0f4a810448b4e600fc5903` |
| `CombinedArms-CASC_V1.10.1-x86-winportable.zip` | 248,957,683 B | `da03861b66bf965fb73b7d2ee169663622556293c6354dcec726e1936123eceb` |
| `CombinedArms-CASC_V1.10.1-x64.exe` | 230,415,432 B | `f9606e8efe82331af59827a687b5b7f621b9943d0b8a9f40c7b8fd98df16215c` |
| `CombinedArms-CASC_V1.10.1-x64-winportable.zip` | 252,307,707 B | `0c5d04bb3af45a48cbe8545c960bf90b4a19ac3445b1d91317f90cecd01f3276` |
| `CombinedArms-CASC_V1.10.1-x86_64.AppImage` | 239,970,808 B | `2020f21c178af8ebde9aab35b090496fab72098ca67333bb68dbaca21a5c3ddc` |

同目录包含 `SHA256SUMS.txt`。

Android（`v1100_android` 分支构建，产物在 `out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10.1-android-arm64.apk` | 248,473,453 B | `fceb905e6d13f793f0bd6d151cf47b3ae28dcf893ee87ae31836d0ff2858c4d8` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10.1`，`versionCode=7`，`minSdk=24`，`targetSdk=36`，`arm64-v8a`，debug 签名。

## 构建命令

Windows + Linux（Linux 环境）：

```bash
cd /home/castle/Desktop/ca_mod_1100_trans/CAmod
export DOTNET_CLI_HOME=/tmp/ca-dotnet-home
export DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_NOLOGO=1
mkdir -p out_CASC_V1.10.1
./packaging/package-all.sh CASC_V1.10.1 "$(pwd)/out_CASC_V1.10.1"
```

本次实际分步执行：

```bash
# Windows：使用 workspace 本地 Wine 前缀，并用 bwrap 绑定 /run/user/1000
WINEPREFIX="$PWD/.wine-ca" WINEDEBUG=-all \
  bwrap --dev-bind / / --bind "$PWD/.run-ca" /run/user/1000 --chdir "$PWD" \
  ./packaging/windows/buildpackage.sh CASC_V1.10.1 "$PWD/out_CASC_V1.10.1"

# Linux AppImage：无 FUSE 环境
APPIMAGE_EXTRACT_AND_RUN=1 ./packaging/linux/buildpackage.sh CASC_V1.10.1 "$PWD/out_CASC_V1.10.1"

# Android（切到 v1100_android 分支后）
sh CA.Android/build-apk.sh
```

## 校验结果

| 校验项 | 结果 |
|---|---|
| 两个 `winportable.zip` 完整性（`unzip -t`） | 通过 |
| 5 个 Windows/Linux 包内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10.1` |
| 包内 `VERSION` | `v1100_cs` |
| 包内 1.10.1 文本 | 通过：ca19 主线/合作简报已含“监督者正在改变我军”，ca54 已含“统御尖塔” |
| AppImage 内 `SDL2.so` | SHA256 `ee3ccdd9b5fead3ea6b55622df02b962ef7f0afd6dc193139e5b9c088f56a43f`，与 `native/linux-x64/SDL2.so` 一致，包含 IBus D-Bus 输入法后端 |
| Android APK 元数据 | `versionCode=7`，`versionName=CASC_V1.10.1`，`arm64-v8a` |
| Android APK 签名 | `apksigner` v2/v3 校验通过 |
| Android APK 内 `mods/ca/mod.yaml` | `CASC_V1.10.1`，包含 1.10.1 文本与 Android 队伍操作栏文案 |

## 说明

- Windows 构建时的既有 NSIS 警告：`unknown variable/constant "{DISCORD_APP_ID}"`，不影响安装包生成。
- Linux AppImage 构建时有 AppImage 工具的文件权限提示，AppImage 仍成功生成。
- 本次环境没有 Xvfb/模拟器/真机，未做 AppImage 启动冒烟和 Android 真机启动验证。
- `out_CASC_V1.10.1/`、`out_android/` 均不纳入 Git；Windows/Linux 包基于 `v1100_cs`，Android 包基于合并了 1.10.1 文本的 `v1100_android`。
