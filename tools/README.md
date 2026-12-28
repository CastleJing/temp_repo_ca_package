# OpenRA YAML 回归对比工具

`yaml_regression_check.py` 用于在本地化移植、规则整理或版本更新后，对比两个 Git 版本的游戏规则 YAML。它会：

1. 使用与 OpenRA MiniYaml 兼容的解析规则加载 YAML（支持 tab/4 空格缩进、注释、`\#`、重复键合并）。
2. 规范化后重新序列化，去除注释和缩进风格差异。
3. 默认忽略翻译文本，包括：
   - 已知翻译字段（`Description`、`Strengths`、`Weaknesses`、`Attributes`、`Briefing`、`Text`、`Title`、`Author`、`Categories`、`Prefix`、`Label` 等）
   - `Tooltip` / `TooltipExtras` 下的 `Name`
   - 值出现在任一版本的 JSON5/FTL 翻译键集合中的字符串
   - `Translations`、`GenericName`、`LocalizationPackage`、`GlyphPrecache`、`FluentMessages` 等本地化专用节点
4. 对比剩余的结构、trait、数值和条件字段；有差异时输出 unified diff，并返回退出码 1。

## 用法

```bash
# 默认对比 mods/ca/rules、weapons、maps、missions
python3 tools/yaml_regression_check.py 1.10 HEAD

# 指定对比目录
python3 tools/yaml_regression_check.py backup/v1100_cs-pre-i18n HEAD \
  --paths mods/ca/rules mods/ca/weapons

# 导出两个版本规范化后的 YAML（翻译值显示为 <TRANSLATION>）
python3 tools/yaml_regression_check.py 1.10 HEAD --dump-dir /tmp/yaml-dump

# 对比原始规范化结果（不忽略翻译文本）
python3 tools/yaml_regression_check.py 1.10 HEAD --raw

# 在引擎仓库中比较引擎 mod 数据
cd engine
python3 ../tools/yaml_regression_check.py <base> <target> --repo . \
  --paths mods/common mods/cnc mods/ra mods/d2k
```

无差异时返回 0；有差异时输出差异文件并返回 1。

## 示例结果

在移除 `CDRN` 误加的 `KillsSelf` 后：

```text
$ python3 tools/yaml_regression_check.py backup/v1100_cs-pre-i18n HEAD
No YAML differences after normalization (407 files checked).
```

在修复前提交 `f23a5db21^` 上检查可以识别出该回归：

```text
### mods/ca/rules/vehicles.yaml
@@ -9038,6 +9038,8 @@
 	EncyclopediaExtras:
 		Subfaction: yuri
+	KillsSelf:
+		RequiresCondition: invulnerability
```

## 范围与限制

- 默认范围不包含 `mods/ca/mod.yaml`、`mods/ca/missions.yaml` 等本地化索引文件；这些文件的差异主要是翻译键迁移。需要检查时可通过 `--paths` 显式加入。
- 工具只比较 YAML 文本结构，不执行 OpenRA 规则继承解析；重复键按 MiniYaml 的合并规则归一化，但不会把 `Inherits` 展开为最终 effective rules。
- Lua 脚本不在本工具比较范围内。
