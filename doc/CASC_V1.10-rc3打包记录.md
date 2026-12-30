# CASC_V1.10-rc3 打包记录

> 打包日期：2026-12-29  
> 版本号：`CASC_V1.10-rc3`（`version.txt` 唯一来源）  
> 引擎：`v1100_cs`（Android 构建使用 `v1100_android` 分支）  
> 本版新增：俄语机翻语言包；设置菜单语言名标注为“俄语（机翻）”。

## 本机产物

Windows x86/x64 与 Linux AppImage（`out_CASC_V1.10-rc3/`，含 `SHA256SUMS.txt`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc3-x86.exe` | 227,795,822 B | `8098ff61deb2cc062d5b3e8fe604017b8ad8781d246e6cfce6b677cbd2219bd5` |
| `CombinedArms-CASC_V1.10-rc3-x86-winportable.zip` | 249,308,692 B | `5b55938c09a2fa3faabdbe8b1e843d96f96a921dfdf8af59c62fc0cab8adec8d` |
| `CombinedArms-CASC_V1.10-rc3-x64.exe` | 230,672,599 B | `463f97abdd56f5f05633281747e7beac86546ce8119e248c23892b38dd7c6ae2` |
| `CombinedArms-CASC_V1.10-rc3-x64-winportable.zip` | 252,647,448 B | `137d5fae306571ef2a5243b98165d9533ab959c26990774fa4fccf62ecbe2273` |
| `CombinedArms-CASC_V1.10-rc3-x86_64.AppImage` | 240,241,144 B | `358f601934e1ff08c6811da3d5d1442f1c633f75f83de48951bb66bb0bef2811` |

Android（`out_android/`）：

| 文件 | 大小 | SHA256 |
|---|---:|---|
| `CombinedArms-CASC_V1.10-rc3-android-arm64.apk` | 248,842,093 B | `293cd8738562c5792fb0754485c696ce258840a5a7a57b9a92efdb738bbf988c` |

Android 包信息：`net.openra.android.ca`，`versionName=CASC_V1.10-rc3`，`versionCode=13`，`arm64-v8a`。

macOS：本次未重新构建 DMG；rc2 的 macOS 备用包仍保留。

## 本版内容

- 新增 `ru` 语言：引擎语言表、7 个 CA 语言表、主线/合作 116 个任务的 `ru.json5` / `metadata_ru.json5`。
- 所有 116 个任务 `map.yaml` 的 `Translations` 增加俄语文件。
- 设置 → 显示 → 语言显示：
  - 中文界面：**俄语（机翻）**
  - 英文界面：**Russian (machine translation)**
  - 俄语界面：**Русский (машинный перевод)**
- 俄语字体配置、字形预缓存、`LocalizationPackage` / `GlyphPrecache` / `LanguageFonts` 已接入。
- 翻译使用术语表/人物表与本地 `qwen3:14b`；旧俄语 JSON5 作为翻译记忆复用。

## 校验结果

| 校验项 | 结果 |
|---|---|
| 桌面 zip 内 `mods/ca/mod.yaml` 版本 | `CASC_V1.10-rc3` |
| 设置菜单语言名（zh/en/ru） | 已确认分别包含「俄语（机翻）」/`Russian (machine translation)`/`Русский (машинный перевод)` |
| 俄语文件完整性（引擎/7 个 CA 表/任务 232 文件/116 地图引用） | 通过；键与占位符检查无缺失；部分旧翻译记忆换行数不同 |
| 任务 232 个 `ru`/`metadata_ru` 文件 | 存在；116 个 `map.yaml` 已引用 |
| APK 元数据 | `versionCode=13`，`versionName=CASC_V1.10-rc3`，`arm64-v8a` |
| APK 内 `mods/ca/mod.yaml` 与 ru 文件 | 已确认版本、语言表和任务 ru 文件存在 |
| 字节码/引擎构建 | Windows x86/x64、Linux AppImage、Android APK 均构建成功 |
| `OpenRA.Utility ca --check-yaml` | 600 秒超时；输出持续为 `Testing map: Map-Title`，未报规则错误，未完成全量扫描 |

## 已知限制

- 俄语为机翻初稿；未经过母语审校，旧翻译记忆与新模型翻译存在风格和术语不统一。
- 部分旧翻译记忆与英文源的换行数不同；不影响键/占位符，但可能影响局部 UI 排版。
- 多人地图 `.oramap` 的标题/作者/类别字面量仍是英文。
- 语音/视频/音效未处理。
- 没有 Xvfb/真机条件；仅做文件与内容校验，未实机启动。
- `out_CASC_V1.10-rc3/`、`out_android/` 不纳入 Git。
