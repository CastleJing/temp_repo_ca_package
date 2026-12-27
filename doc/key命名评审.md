# Key 命名评审：1.08.2 → 1.09（diff5）

> 评审日期：2026-08-08
> 数据来源：tmp/diff5/（1082 与 109 全量位置对比，共 4706 条）
> 评审范围：mods/ca/languages/ 全部 en/zh 语言文件 + 对应 rules/chrome 引用

## 一、结论摘要

1. **1082 → 109 期间 key 零改名**：diff5 全部条目的 key_1082 与 key_109 完全一致（0 处变化），1.09 迁移遗留的 `-Name2/-Description2` 后缀已在先前清理完毕（见 tmp/remove_key2_suffix.py）。
2. **en/zh key 集合完全一致**：无 en-only、无 zh-only、无跨文件重复 key，基础卫生状况良好。
3. 发现 **3 类命名不一致（P1–P3）** 与 **1 类确认合理的命名（P4）**，详见下。
4. **改名单于 2026-08-08 全部执行完毕**（rules yaml 引用 + en + zh 三处同步）：P1 改名 25 键、P2 改名 34 键、P3 删除死键 30 个。执行后全量引用检查通过（yaml 引用 3120 键全部存在于语言表，0 缺失；en/zh key 集合一致）。后续命名约定见《doc/键名命名规范.md》。

## 二、待整改问题

### P1. `-EncyclopediaExtras-Description`（24 个）与 `-EncyclopediaExtrasDescription`（155 个）并存

- 同一字段（`EncyclopediaExtras.Description`）存在两种 key 拼写：带连字符 24 个 vs 无连字符 155 个；另有 13 个 `-EncyclopediaExtrasName` 均无连字符。无连字符为绝对主流。
- 根因：rules/encyclopedia.yaml 中手写 key 值不一致（155 处写 `Actor-xxx-EncyclopediaExtrasDescription`，24 处写 `Actor-xxx-EncyclopediaExtras-Description`）。
- **建议：24 个带连字符 key 统一改为 `-EncyclopediaExtrasDescription`**。
- 影响面：rules/encyclopedia.yaml（24 处引用）+ ui-actor-en.json5（24 键）+ ui-actor-zh.json5（24 键）。
- 24 键清单（en/zh 两侧同名）：

```
Actor-encyclopedia.buffs.ironcurtain-EncyclopediaExtras-Description
Actor-encyclopedia.debuffs.jammed-EncyclopediaExtras-Description
Actor-encyclopedia.debuffs.underminedfoundation-EncyclopediaExtras-Description
Actor-encyclopedia.ifv.spy-EncyclopediaExtras-Description
Actor-encyclopedia.power.assassinsquad-EncyclopediaExtras-Description
Actor-encyclopedia.power.atomicammo-EncyclopediaExtras-Description
Actor-encyclopedia.power.chemmissile-EncyclopediaExtras-Description
Actor-encyclopedia.power.chronoshift-EncyclopediaExtras-Description
Actor-encyclopedia.power.colonyspike-EncyclopediaExtras-Description
Actor-encyclopedia.power.confessorcabal-EncyclopediaExtras-Description
Actor-encyclopedia.power.fleetrecall-EncyclopediaExtras-Description
Actor-encyclopedia.power.forceshield-EncyclopediaExtras-Description
Actor-encyclopedia.power.frenzy-EncyclopediaExtras-Description
Actor-encyclopedia.power.gateway-EncyclopediaExtras-Description
Actor-encyclopedia.power.greatercoalescence-EncyclopediaExtras-Description
Actor-encyclopedia.power.hackercell-EncyclopediaExtras-Description
Actor-encyclopedia.power.heroes-EncyclopediaExtras-Description
Actor-encyclopedia.power.ichorspike-EncyclopediaExtras-Description
Actor-encyclopedia.power.recondrone-EncyclopediaExtras-Description
Actor-encyclopedia.power.shadowteam-EncyclopediaExtras-Description
Actor-encyclopedia.power.techhack-EncyclopediaExtras-Description
Actor-encyclopedia.power.tibstealth-EncyclopediaExtras-Description
Actor-encyclopedia.power.voidspike-EncyclopediaExtras-Description
Actor-encyclopedia.tips.general-EncyclopediaExtras-Description
```

### P2. `-Desc`（34 个）缩写与 `-Description`（610 个）全称并存

- 全部集中在 ui-game-en.json5 / ui-game-zh.json5：8 个大厅选项 + 26 个阵营简介。
- 根因：rules/player.yaml、rules/world.yaml 中手写 key 值用了缩写（如 `Description: Game-CA-Lobby-BalancedHarvesting-Desc`），而其余 610 个字段均用全称 `-Description`。
- **建议：34 个 `-Desc` key 统一改为 `-Description`**。
- 影响面：rules/player.yaml、rules/world.yaml 引用处 + ui-game-en.json5（34 键）+ ui-game-zh.json5（34 键）。
- 34 键清单：

```
Game-CA-Lobby-BalancedHarvesting-Desc        Game-Faction-Arc-Desc
Game-CA-Lobby-FastRegrowth-Desc              Game-Faction-Blackh-Desc
Game-CA-Lobby-ForceShield-Desc               Game-Faction-Collector-Desc
Game-CA-Lobby-KillBounties-Desc              Game-Faction-Eagle-Desc
Game-CA-Lobby-NavalUnits-Desc                Game-Faction-England-Desc
Game-CA-Lobby-QueueType-Desc                 Game-Faction-France-Desc
Game-CA-Lobby-RedeployableMcvs-Desc          Game-Faction-Germany-Desc
Game-CA-Lobby-RevealOnFire-Desc              Game-Faction-Harbinger-Desc
                                             Game-Faction-Iraq-Desc
                                             Game-Faction-Legion-Desc
                                             Game-Faction-Marked-Desc
                                             Game-Faction-Randomallies-Desc
                                             Game-Faction-Random-Desc
                                             Game-Faction-Randomgdi-Desc
                                             Game-Faction-Randomnod-Desc
                                             Game-Faction-Randomscrin-Desc
                                             Game-Faction-Randomsoviet-Desc
                                             Game-Faction-Reaper-Desc
                                             Game-Faction-Russia-Desc
                                             Game-Faction-Shadow-Desc
                                             Game-Faction-Talon-Desc
                                             Game-Faction-Traveler-Desc
                                             Game-Faction-Ukraine-Desc
                                             Game-Faction-Usa-Desc
                                             Game-Faction-Yuri-Desc
                                             Game-Faction-Zocom-Desc
```

### P3. `Encyclopedia-Category-*` 死键（30 个，已删除）— 修正后的分析

> **重要修正**：初版评审误以为分类键由 `Categories:`（复数）值生成。经查证：
> - 图鉴键由 OpenRA.Mods.CA/Widgets/Logic/EncyclopediaLogicCA.cs 仅从 `Encyclopedia.Category`（**单数**字段，引擎 EncyclopediaInfo 定义）生成：按 `;` 拆多分类、按 `/` 拆路径、各段去空格后以 `-` 连接，且每个路径前缀（如 `GDI/Vehicles` 的 `GDI`）也生成键。
> - rules 中的 `Categories:`（复数，62 处）属于 `Buildable` 调色板分类，**与图鉴无关**。
> - 语言文件中 30 个分类键没有任何 `Category:`（单数）值能生成它们，1082 与 109 两版代码均不会引用，属**死键**：
>   - 16 个为 109 迁移时误加（1082 快照中不存在，疑似把 Buildable 调色板分类当成图鉴分类）：`Building`、`Civilianbuilding`、`Civilianinfantry`、`Critter`、`Decoration`、`Defense`、`Fake`、`Husk`、`Resourcespawn`、`Ship`、`System`、`Techbuilding`、`Tree`、`Upgrade`、`Vehicle`、`Wall`
>   - 14 个为 1082 遗留的单段重复键（显示值已被组合键覆盖）：`Aircraft`、`Buffs`、`Buildings`、`Debuffs`、`Defenses`、`Infantry`、`Naval`、`SharedSupportPowers`、`StolenTechs`、`SupportPowers`、`TechBuildings`、`Tips`、`Upgrades`、`Vehicles`
>   - 佐证：死键 `StolenTechs` 的值为「通用支援能力」（从 `SharedSupportPowers` 复制错误），显示值质量也说明其从未被使用。
- **已执行（2026-08-08，经确认）**：从 ui-actor-en.json5 / ui-actor-zh.json5 各删除这 30 个键（无任何 yaml 引用需改动）。删除后剩余 52 个分类键全部为活键（6 个顶级阵营/其他 + 46 个组合键），命名与 C# 生成公式完全一致。

## 三、确认合理、无需变更（P4）

| key 模式 | 数量 | 结论 |
|---|---|---|
| `Actor-powerproxy.airborne-SupportPower-Name` 等 `-SupportPower-Name` | 2 | 与同 actor 的 `-Name` 字段刻意区分（历史 key2 清理时已定为活引用键），合理保留 |
| `Actor-World-MPStartUnits_*-ClassName` | 5 | 与 rules/world.yaml 中 `ClassName:` 字段同名，合理保留 |
| `Actor-encyclopedia.power.xxx-*` 等带点号的 actor 前缀 | — | 点号为引擎 actor id 本身，非命名问题 |
| `-level1/-level2/-upgrade1/-inspiration2` 等数字后缀 | — | 为真实 actor id（Inspiration I/II 等不同单位），非重复后缀，合理保留 |
| 带点号的 `-Tiberium-Name`、`-BlackTiberium-Name` 等 | 4 | 资源类 actor 命名，合理保留 |

## 四、执行记录（2026-08-08 已完成）

1. **P1**：24 个 `-EncyclopediaExtras-Description` + 1 个 `-EncyclopediaExtras-Name`（Actor-DELP）→ 统一为无连字符 `-EncyclopediaExtrasDescription` / `-EncyclopediaExtrasName`。同步修改 rules/encyclopedia.yaml（24 处）、rules/vehicles.yaml（1 处）、ui-actor-en.json5（25 键）、ui-actor-zh.json5（25 键）。
2. **P2**：34 个 `-Desc` → `-Description`。同步修改 rules/player.yaml（8 处）、rules/world.yaml（26 处）、ui-game-en.json5（34 键）、ui-game-zh.json5（34 键）。
3. **P3**：删除 30 个死键（见上节），en/zh 各删 30 行。
4. 执行后全量验证：yaml 引用键 3120 个全部存在于语言表（0 缺失）、en/zh key 集合一致、json5 解析正常。后续新增/改名请遵循《doc/键名命名规范.md》。

## 附录：本次任务中已完成的中文数字微调（不属于 key 评审）

1082 → 109 英文仅数字变更、中文已同步的 4 个键。

> **修改位置：tmp/diff5/规则/仅英文差异/109.json5（zh 字段），待人工审阅通过后再进仓库翻译文件**（mods/ca/languages/ui-actor-zh.json5 本次未改动）。

| key | 英文变化 | 中文修改 |
|---|---|---|
| Actor-KIRO-Weaknesses | +33% → +50% | 伤害提升33% → 提升50% |
| Actor-encyclopedia.buffs.inspiration-Strengths | +30% → +15% 移速 | 移动速度提升30% → 15% |
| Actor-encyclopedia.buffs.inspiration2-Strengths | +40% → +30% 移速 | 移动速度提升40% → 30% |
| Actor-HQ.UPG-Attributes | 60 秒 → 15 秒收款间隔 | 每分钟 → 每15秒 |

> 注：`Actor-HQ.UPG-Attributes` 中「每名驻扎其中的黑客每分钟提供$75资金」一行英文未变（`Income increased by $75 per garrisoned Hacker`，无时间单位），按"仅英文数字变更才改"的原则未动；但实际游戏机制（CashTrickler@Hacker* 的 Interval=375 刻度 = 15 秒）下该行"每分钟"已不准确，建议审阅时一并决定是否处理为"每15秒"。
