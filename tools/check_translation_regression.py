#!/usr/bin/env python3
"""Regression checklist for Chinese localization and the immature-language UI."""
from __future__ import annotations

import argparse
import json
import json5
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "engine/mods/common/languages/zh.json5"
ZH_CA = ROOT / "mods/ca/languages/actors-units-zh.json5"


def load_json5(path: Path):
    return json5.load(open(path, encoding="utf-8-sig"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args()

    engine_zh = load_json5(ZH)
    units_zh = load_json5(ZH_CA)
    ui_actor_zh = load_json5(ROOT / "mods/ca/languages/ui-actor-zh.json5")
    support_zh = load_json5(ROOT / "mods/ca/languages/actors-supportpower-zh.json5")
    results = []

    def check(test_id, title, condition, detail="", warning=False):
        results.append({
            "id": test_id,
            "title": title,
            "status": "WARN" if warning and not condition else ("PASS" if condition else "FAIL"),
            "detail": detail,
        })

    def warn(test_id, title, condition, detail=""):
        results.append({"id": test_id, "title": title, "status": "WARN" if not condition else "PASS", "detail": detail})

    def zh_value(dictionary, key):
        return dictionary.get(key, "")

    # Structural checks.
    parse_errors = []
    for path in sorted((ROOT / "engine/mods/common/languages").glob("*.json5")) + sorted(
        (ROOT / "mods/ca/languages").glob("*-zh.json5")
    ):
        try:
            load_json5(path)
        except Exception as exc:  # noqa: BLE001
            parse_errors.append(f"{path.relative_to(ROOT)}: {exc}")
    check("STRUCT-01", "中文/英文语言表均可解析", not parse_errors, "; ".join(parse_errors[:3]))

    # Delegated structural checker: code arguments and active placeholders.
    placeholder = subprocess.run(
        [sys.executable, str(ROOT / "tools/check_translation_placeholders.py"), "--active-only"],
        cwd=ROOT, text=True, capture_output=True,
    )
    check("PLACEHOLDER-01", "活跃占位符与 C# 调用参数一致", placeholder.returncode == 0,
          placeholder.stdout[-1200:] if placeholder.returncode else "")

    # P0/P1 Chinese copy defects from the 2026-12-29 audit.
    expected = {
        "Chrome-Dialog-ErrorMaxPlayer-Confirm": "返回",
        "Chrome-Dialog-ServerCreationFailed-Cancel": "返回",
        "Chrome-Dialog-KickClient-Prompt": "踢出 {player}？",
        "Chrome-Dialog-KickSpectators-Prompt": "确定要踢出 {count} 名观战者吗？",
        "Chrome-MainMenu-Prompts-DescLine2": "您稍后可以在“设置”选单中进行详细改动",
        "Game-KeyCode-Backspace": "退格",
        "Game-Trait-LobbyBoleanOption-Message": "{playerName} {option} {name}.",
        "Game-UnitOrders-Pause": "{player}暂停了游戏",
        "Game-UnitOrders-Unpause": "{player}恢复了游戏",
    }
    for key, want in expected.items():
        got = zh_value(engine_zh, key)
        check(f"ZH-{key}", f"{key} 中文文案", got == want, f"got={got!r}, want={want!r}")

    for key, want in {
        "Actor-TSLAORSTEK-Description": "特斯拉线圈或苏联科技中心",
        "Actor-TSLAORSTEK-Name": "特斯拉线圈或苏联科技中心",
    }.items():
        got = zh_value(units_zh, key)
        check(f"ZH-{key}", f"{key} 中文文案", got == want, f"got={got!r}, want={want!r}")

    # Review corrections that should stay fixed.
    check("REVIEW-01", "苏联英雄说明包含政委光环范围",
          "政委光环" in zh_value(support_zh, "Actor-supportpower.heroesofunion-Description"))
    check("REVIEW-02", "苏联英雄百科说明包含政委光环范围",
          "政委光环" in zh_value(ui_actor_zh, "Actor-encyclopedia.power.heroes-EncyclopediaExtrasDescription"))
    check("REVIEW-03", "防空说明包含蓝晶机甲和轨道炮泰坦机甲",
          "蓝晶机甲" in zh_value(ui_actor_zh, "Actor-encyclopedia.tips.general-EncyclopediaExtrasDescription")
          and "轨道炮泰坦机甲" in zh_value(ui_actor_zh, "Actor-gyro.upgrade-Description"))
    check("REVIEW-04", "生产优化说明采用四类建筑任意一层",
          "雷达、维修平台、盟军战地司令部或科技中心" in zh_value(
              ui_actor_zh, "Actor-encyclopedia.tips.general-EncyclopediaExtrasDescription"))
    check("REVIEW-05", "Hammerhead 术语一致",
          all("锤头火箭弹" in str(v) for v in [
              zh_value(units_zh, "Actor-hammerhead.upgrade-Name"),
              zh_value(ui_actor_zh, "Actor-hold.strat-Description"),
              zh_value(ui_actor_zh, "Actor-stratmiss.upgrade-Description"),
          ]))

    # Immature-language setting feature from the previous task.
    localization = (ROOT / "mods/ca/localization.yaml").read_text(encoding="utf-8")
    layout = (ROOT / "mods/ca/chrome/settings-display.yaml").read_text(encoding="utf-8")
    en_engine = load_json5(ROOT / "engine/mods/common/languages/en.json5")
    ru_engine = load_json5(ROOT / "engine/mods/common/languages/ru.json5")
    source = {
        "engine/OpenRA.Game/Manifest.cs": (ROOT / "engine/OpenRA.Game/Manifest.cs").read_text(encoding="utf-8"),
        "engine/OpenRA.Game/Game.cs": (ROOT / "engine/OpenRA.Game/Game.cs").read_text(encoding="utf-8"),
        "engine/OpenRA.Game/Settings.cs": (ROOT / "engine/OpenRA.Game/Settings.cs").read_text(encoding="utf-8"),
        "engine/OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs":
            (ROOT / "engine/OpenRA.Mods.Common/Widgets/Logic/Settings/DisplaySettingsLogic.cs").read_text(encoding="utf-8"),
    }
    check("LANGUAGE-01", "localization.yaml 声明 ru 为不成熟语言", "ImmatureLanguages: ru" in localization)
    check("LANGUAGE-02", "语言菜单中文标注为俄语（机翻）",
          engine_zh.get("Setting-Language-ru") == "俄语（机翻）")
    check("LANGUAGE-03", "语言菜单英文/俄文标注包含机翻含义",
          en_engine.get("Setting-Language-ru") == "Russian (machine translation)"
          and ru_engine.get("Setting-Language-ru") == "Русский (машинный перевод)")
    check("LANGUAGE-04", "设置页包含不成熟翻译复选框",
          "Checkbox@IMMATURE_TRANSLATIONS_CHECKBOX" in layout
          and "Chrome-Setting-Player-ShowImmatureLanguages" in layout)
    source_text = "\n".join(source.values())
    check("LANGUAGE-05", "代码实现按 ShowImmatureLanguages 过滤",
          all(term in source_text for term in [
              "ImmatureLanguages", "ShowImmatureLanguages", "GetVisibleLanguages", "ApplyLanguageVisibility"
          ]))

    # Route A hack translation package.
    hack_tables = {
        lang: load_json5(ROOT / f"mods/ca/hack/languages/hack-{lang}.json5")
        for lang in ("en", "zh", "ru")
    }
    check("HACK-01", "hack 翻译表包含联机伪装设置文案",
          all(table.get("Hack-Setting-Player-SpoofMultiplayerVersion") for table in hack_tables.values()))
    check("HACK-02", "hack 翻译表不再重复维护旧键翻译",
          all(not any(key.startswith("notification-") for key in table) for table in hack_tables.values()))
    check("HACK-03", "hack 翻译表已注册到本地化列表",
          all(f"ca|hack/languages/hack-{lang}.json5" in localization for lang in ("en", "zh", "ru")))
    check("SPOOF-01", "设置页与主菜单接入联机伪装入口",
          "SPOOF_MULTIPLAYER_VERSION_CHECKBOX" in layout
          and "Hack-Setting-Player-SpoofMultiplayerVersion" in layout
          and "SPOOF_VERSION_LABEL" in (ROOT / "mods/ca/chrome/mainmenu.yaml").read_text(encoding="utf-8"))
    server_legacy_map = (ROOT / "engine/OpenRA.Game/Network/LegacyServerMessages.cs").read_text(
        encoding="utf-8")
    check("SPOOF-02", "联机伪装目标来自 mod.yaml 元数据",
          "UpstreamVersion: 1.10" in (ROOT / "mods/ca/mod.yaml").read_text(encoding="utf-8")
          and "UpstreamVersion" in (ROOT / "engine/OpenRA.Game/Game.cs").read_text(encoding="utf-8"))
    check("SPOOF-03", "主机模式向旧客户端发送旧版消息键",
          all(key in server_legacy_map for key in (
              "Game-Server-Handshake-RequiresPassword",
              "Game-Common-Server-KickPlayer",
              "Game-Common-Server-MapChanged",
              "Game-Common-Server-LobbySettingNotification",
              "Game-Trait-LobbyOption-Message",
              "Game-Server-UnknownCommand",
          )))
    check("SPOOF-04", "客户端接收旧服务器消息时映射回新键",
          "MapIncomingKey" in server_legacy_map
          and "LegacyIncomingKeys" in server_legacy_map
          and "MapIncomingArgs" in server_legacy_map)

    # Known cross-language / terminology gaps: warnings, not Chinese regressions.
    tiejing = []
    for path in sorted((ROOT / "mods/ca/languages").glob("*-zh.json5")):
        data = load_json5(path)
        for key, value in data.items():
            if isinstance(value, str) and "泰晶" in value:
                tiejing.append(f"{path.name}:{key}")
    warn("TERM-01", "泰晶/泰伯利亚术语统一待确认", not tiejing,
         "泰晶=" + str(len(tiejing)) + " 处: " + ", ".join(tiejing[:6]))

    extra_metadata = []
    for path in sorted((ROOT / "mods/ca/missions").glob("*/*/metadata_zh.json5")):
        en_path = path.with_name("metadata_en.json5")
        if not en_path.exists():
            continue
        en_keys = set(load_json5(en_path))
        extra = sorted(set(load_json5(path)) - en_keys)
        if extra:
            extra_metadata.append(f"{path.parent.name}:{','.join(extra)}")
    warn("SOURCE-01", "任务 metadata 中文独有键待确认", not extra_metadata,
         "共 " + str(len(extra_metadata)) + " 个任务目录")

    source_warnings = []
    en_ui = load_json5(ROOT / "mods/ca/languages/ui-actor-en.json5")
    en_support = load_json5(ROOT / "mods/ca/languages/actors-supportpower-en.json5")
    en_engine_kick = en_engine.get("Chrome-Dialog-KickSpectators-Prompt", "")
    if "{ $count" in en_engine_kick:
        source_warnings.append("Chrome-Dialog-KickSpectators-Prompt 英文仍为未展开 Fluent")
    if "1 minute" in en_ui.get("Actor-encyclopedia.power.heroes-EncyclopediaExtrasDescription", ""):
        source_warnings.append("英雄百科英文仍为 1 分钟旧机制")
    if "aura" not in en_support.get("Actor-supportpower.heroesofunion-Description", ""):
        source_warnings.append("英雄支援英文缺少政委光环范围说明")
    if "Radar or Service Depot" in en_ui.get("Actor-encyclopedia.tips.general-EncyclopediaExtrasDescription", ""):
        source_warnings.append("生产优化英文仍按旧建筑分层")
    warn("SOURCE-02", "英文源与最新规则/评审同步", not source_warnings,
         "; ".join(source_warnings))

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print("Translation regression checklist")
        for item in results:
            print(f"{item['status']:4s} {item['id']}: {item['title']}")
            if item["detail"] and item["status"] != "PASS":
                print(f"       {item['detail']}")
        passed = sum(r["status"] == "PASS" for r in results)
        failed = sum(r["status"] == "FAIL" for r in results)
        warned = sum(r["status"] == "WARN" for r in results)
        print(f"\nSummary: {passed} passed, {failed} failed, {warned} warnings")

    has_failure = any(r["status"] == "FAIL" for r in results)
    has_warning = any(r["status"] == "WARN" for r in results)
    return 1 if has_failure or (args.strict and has_warning) else 0


if __name__ == "__main__":
    raise SystemExit(main())
