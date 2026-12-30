# CASC_V1.10-rc4 打包记录

> 打包日期：2026-12-29  
> 版本号：`CASC_V1.10-rc4`（`version.txt` 唯一来源）  
> 引擎：`v1100_cs`（Android 构建使用 `v1100_android` 分支）  
> 本版新增：不成熟翻译复选框；中文翻译缺陷修复；联机版本伪装为上游 Combined Arms 1.10；旧版 Fluent 消息键双向映射。

## 本机产物

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10-rc4/`，含 `SHA256SUMS.txt`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc4-x86.exe` | 227,809,890 B | `6f6b3ef7e81b4d485f2a6f7eb4f9f03a7cc9ddcab33e0fadcf2ba49adc6de39a` |
| `CombinedArms-CASC_V1.10-rc4-x86-winportable.zip` | 249,766,796 B | `68c69ae4703e237b71c097b435579e61f5ac0bf1cee5ce6e24ecccc153e2bcf5` |
| `CombinedArms-CASC_V1.10-rc4-x64.exe` | 230,681,136 B | `c09b013b39f4215b63a7a27adf99a2aedb235dc78db9694e0c880ce7b47dbd45` |
| `CombinedArms-CASC_V1.10-rc4-x64-winportable.zip` | 252,691,769 B | `250f29dbeec70c88cb60843963a1ff879130e1dfa392fab6690cec2403aa9e45` |
| `CombinedArms-CASC_V1.10-rc4-x86_64.AppImage` | 240,224,760 B | `82c0a1f12ecf986906baca83709095c3f0a5ffad24dd08245a0d5bd3f85874a9` |

Android（`out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc4-android-arm64.apk` | 248,846,189 B | `a7296db4d30ca7be24cb0397be0b4b08de7b279135b13658f7dfb4d999e2ffed` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10-rc4`，`versionCode=14`，`arm64-v8a`。

macOS：本次未重新构建 DMG；rc2 的 macOS 备用包仍保留。

## 本版内容

- 设置 → 显示新增“不成熟的翻译”复选框，控制是否显示不成熟语言。
- 修复中文翻译缺陷，并加入翻译占位符/回归检查脚本。
- 设置 → 显示新增“在联机时伪装为 v1.10”。
- 联机握手、服务端校验、服务器列表查询与兼容判断统一使用 `Metadata.UpstreamVersion`（`1.10`）。
- 主机模式向旧版 v1.10 客户端发送旧版 `notification-*` 消息键和旧参数名。
- 客户端接收旧版服务器的 `FluentMessage` / `ServerError` / `AuthenticationError` 时映射回当前键。
- hack 语言表保留联机伪装设置的新文案键；旧键翻译不再重复维护。

## 校验结果

| 校验项 | 结果 |
|---|---|
| 桌面 zip 内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10-rc4` |
| 桌面 zip 内 `UpstreamVersion` 元数据 | `1.10`，打包后未被覆盖 |
| Android APK 元数据 | `versionCode=14`，`versionName=CASC_V1.10-rc4`，`arm64-v8a` |
| Android APK 内 `mods/ca/mod.yaml` | `Version: CASC_V1.10-rc4`、`UpstreamVersion: 1.10` |
| 构建 | Windows x86/x64、Linux AppImage、Android APK 构建成功 |
| 翻译回归 | `30 passed, 0 failed, 3 warnings` |

## 已知限制

- 未用真实上游 v1.10 客户端进行完整联机实测；旧键双向映射和版本伪装仍需真实环境验证。
- 上游 v1.10 的旧规则/地图内容与当前版本可能存在差异，版本伪装不保证内容完全兼容。
- 未重新构建 macOS 包。
- 本机 Win 打包时通过 Wine 处理启动器资源；Linux AppImage 的 202 条权限警告不影响产物生成。
- `out_CASC_V1.10-rc4/`、`out_android/` 不纳入 Git。
