# CASC_V1.10 打包记录

> 打包日期：2026-12-28  
> 产物目录：`/home/castle/Desktop/ca_mod_1100_trans/CAmod/out_CASC_V1.10`  
> 版本号：`CASC_V1.10`（写入包内 `mods/ca/mod.yaml` 的 `Version` 字段；顶部版本标识同样显示 `CASC_V1.10`）  
> 引擎版本文件：`v1100_cs`

## 产物清单

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-x86.exe` | 227,540,326 B | `c4f7865985f07f4bf5789a5ee463bed4d0744bfd9e5922f8e308b3b3bc801983` |
| `CombinedArms-CASC_V1.10-x86-winportable.zip` | 248,953,605 B | `10f252b621341de9063f799c6f621665a7f030859948855e47920024055649c9` |
| `CombinedArms-CASC_V1.10-x64.exe` | 230,411,955 B | `95d3721a1ea1a900b4f15cca073c5b048cc6c16c3b650166aace5a4678c1e137` |
| `CombinedArms-CASC_V1.10-x64-winportable.zip` | 252,303,599 B | `457d233ccf874e9daed3fc4fc2fd316b0a9df34ced288db4c5039b7724bde617` |
| `CombinedArms-CASC_V1.10-x86_64.AppImage` | 239,966,712 B | `0514e0c302f565b205b89c92606eaed03a569f5dcc03be7bfb0bd91a688a7f9e` |

同目录包含 `SHA256SUMS.txt`。

## 构建命令

```bash
cd /home/castle/Desktop/ca_mod_1100_trans/CAmod
export DOTNET_CLI_HOME=/tmp/ca-dotnet-home
export DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_NOLOGO=1
./packaging/package-all.sh CASC_V1.10 "$(pwd)/out_CASC_V1.10"
```

Linux AppImage 在无 FUSE 的打包环境中使用：

```bash
APPIMAGE_EXTRACT_AND_RUN=1 ./packaging/linux/buildpackage.sh CASC_V1.10 "$(pwd)/out_CASC_V1.10"
```

## 打包相关修正

- `packaging/linux/buildpackage.sh`（提交 `1a7dab113`）：在 AppImage 中安装 `native/linux-x64/SDL2.so`，使发布包包含 ibus/fcitx D-Bus 输入法后端，而不是让上游 SDL2 覆盖。
- 打包时使用本地可写 Wine 前缀与运行目录（`bwrap` 绑定 `/run/user/1000`），仅影响打包环境，不改动产物内容。

## 校验结果

| 校验项 | 结果 |
|---|---|
| Windows x86/x64 安装包内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10` |
| 安装包与便携包内 `VERSION` | `v1100_cs` |
| 两个 `winportable.zip` 完整性（`unzip -t`） | 通过 |
| 新任务与语言文件存在性 | 通过（例如 `mods/ca/missions/main-campaign/ca49-extraction/{en,zh,metadata_en,metadata_zh}.json5`） |
| AppImage 内 SDL2.so | 大小 1,996,112 B，SHA256 `ee3ccdd9b5fead3ea6b55622df02b962ef7f0afd6dc193139e5b9c088f56a43f`，与 `native/linux-x64/SDL2.so` 一致，包含 `org.freedesktop.IBus` |
| AppImage 内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10` |
| AppImage 启动冒烟（Xvfb + Mesa llvmpipe，简体中文） | 通过，进程存活；主菜单中文；右上角版本 `CASC_V1.10`（截图 `doc/test-evidence/07-appimage-main-zh.png`） |

## 非致命警告

- Windows NSIS 构建时有既有警告：`unknown variable/constant "{DISCORD_APP_ID}" detected`（2 次），安装包仍成功生成。
- AppImage 构建时 appimagetool 有 202 条文件权限提示（部分 DLL 为 `0764`），AppImage 仍成功生成并已通过启动冒烟。

## 说明

- 打包使用的是本地 `v1100_cs` 分支与本地引擎提交；Gitee 推送因当前终端没有 Gitee 凭据未完成，自动下载引擎前需先推送 `v1100_cs` 分支。
- `out_CASC_V1.10/` 目录位于仓库工作区内但未纳入 Git 跟踪，避免将约 1.2 GB 的二进制产物提交到仓库。
