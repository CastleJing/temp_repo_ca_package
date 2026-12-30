# CASC_V1.10-rc5 打包记录

> 打包日期：2026-12-31  
> 版本号：`CASC_V1.10-rc5`（`version.txt` 唯一来源）  
> 引擎：`v1100_cs`（Android 使用 `v1100_android` 分支）  
> 本版新增：`mods/ca/CREDITS` 增补 OpenRA中文社区、nOpenRA、huggy12；其余功能沿用 rc4 的联机伪装、旧键双向映射、不成熟翻译开关与中文修复。

## 本机产物

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10-rc5/`，含 `SHA256SUMS.txt`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc5-x86.exe` | 227,810,301 B | `c564952384b965461743d31b5de4e79dd19c5985435d8888c466b9facbff5ac7` |
| `CombinedArms-CASC_V1.10-rc5-x86-winportable.zip` | 249,341,917 B | `d936577c6b93a01a36407c5f2ce9951d3656ef8a183193c6126065ea0af150e8` |
| `CombinedArms-CASC_V1.10-rc5-x64.exe` | 230,681,731 B | `5ca67dfbbff6e8ea3fe3d60ee148e391be6a3bce44ee80096da7b95d33c4667d` |
| `CombinedArms-CASC_V1.10-rc5-x64-winportable.zip` | 252,691,913 B | `dcd69a8758a06e3a879d934554e90e235543416a045f4dd7546a86c9553962dd` |
| `CombinedArms-CASC_V1.10-rc5-x86_64.AppImage` | 240,224,760 B | `e890f49be35d5dd9688a9dce970751b151ad03bd51ce5be33cd7569f7abeea19` |

Android（`out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc5-android-arm64.apk` | 248,846,189 B | `342f2d1ff0a69857c14bac7a3ec148591f4ed52b2c0ad11c6308a46c8ab46255` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10-rc5`，`versionCode=15`，`arm64-v8a`。

macOS：由 `temp/CAmod` 临时仓库通过 GitHub macOS workflow 另行构建；本机未构建 DMG。

## 本版内容

- 鸣谢：新增 OpenRA中文社区、nOpenRA、huggy12（Android 端口基础）。
- 继承 rc4 内容：联机伪装为上游 Combined Arms 1.10、`UpstreamVersion` 元数据、旧版 Fluent 消息双向映射、不成熟翻译复选框、中文翻译修复与回归检查。
- Android 分支同步到 rc5，版本号为 15。

## 校验结果

| 校验项 | 结果 |
|---|---|
| 桌面 zip 内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10-rc5` |
| 桌面 zip 内 `UpstreamVersion` | `1.10` |
| Android APK 元数据 | `versionCode=15`，`versionName=CASC_V1.10-rc5`，`arm64-v8a` |
| Android APK 内 `mods/ca/mod.yaml` | `Version: CASC_V1.10-rc5`、`UpstreamVersion: 1.10` |
| 构建 | Windows x86/x64、Linux AppImage、Android APK 构建成功 |
| macOS 临时仓库 | 已同步到 `v1100_cs` rc5 源码，保留 `macos-build.yml` |

## 已知限制

- macOS DMG 未在本机构建，由临时仓库的 GitHub workflow 生成。
- Linux AppImage 的 202 条权限警告不影响产物生成。
- 未用真实上游 v1.10 客户端做完整联机实测。
- `out_CASC_V1.10-rc5/`、`out_android/` 不纳入 Git。
