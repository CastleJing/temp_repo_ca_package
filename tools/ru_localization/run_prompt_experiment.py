#!/usr/bin/env python3
"""Run local Russian translation prompt-comparison experiments."""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.request
from pathlib import Path
from typing import Any

ENDPOINT = "http://127.0.0.1:11434"
MODEL = "qwen3:14b"
NUM_CTX = 8192
TEMPERATURE = 0.2
TOKEN_RE = re.compile(r"\{[^{}\r\n]+\}|%(?:\d+\$)?[sdif]")
THINK_RE = re.compile(r"<think\b[^>]*>.*?</think\s*>", re.DOTALL | re.IGNORECASE)

GENERIC = """You are a professional English-to-Russian translator for a sci-fi strategy game mod localization. Translate the user's English game text into natural, concise Russian suitable for UI labels, objectives and in-game briefings.

Rules:
- Output ONLY the Russian translation. Do not explain, annotate, quote, greet or repeat the English source.
- Preserve every placeholder exactly as written, including {0}, {1}, {2}, other {tokens}, and printf tokens such as %s or %d. Never translate, rename, reorder, add or remove a placeholder.
- Preserve line breaks and the exact number of lines. Do not merge or split lines.
- Preserve markup, symbols and leading/trailing punctuation.
- Use consistent, idiomatic Russian game-localization terminology and a natural military sci-fi tone.
- Do not add or omit information. For a single word or short UI label, return a single word or short label without an added period."""

GLOSSARY = """Terminology (use exactly; Russian C&C official terms where available):
- GDI — ГСБ; Nod — НОД; Brotherhood of Nod — Братство НОД; Scrin — Скрины (singular: скрин; adjective: скринский)
- Allies — Союзники; Soviet — Советы / советские; Soviet Union — СССР; Reaper-17 — Жнец-17; Traveler-59 — Странник-59
- Kane — Кейн; Yuri — Юрий; Tanya — Таня; Einstein — Эйнштейн; Hawthorne — Хоторн; Stalin — Сталин; Cherdenko — Черденко; Romanov — Романов; Krukov — Крюков; Marinesko — Маринеско; Yegorov — Егоров
- Overlord — Владыка; Supervisor — Надзиратель; Prodigy — Владыка Иллюзий; Mastermind — Манипулятор; Psi-Corps — Пси-корпус; Black Hand — Чёрная рука; Steel Talons — Стальные когти; ZOCOM — ЗОКОМ; Marked — Отмеченные
- Tiberium — Тибериум; ichor — ихор; blue ichor — синий ихор; Ichor Seed — Семя ихора; Chaos Gas — Газ Хаоса; Chaos Drone — Дрон Хаоса
- Overlord's Spire — Шпиль Владыки; Overlord's Wrath — Гнев Владыки; Vanquisher Battleship — Флагман «Покоритель»; Shard Walker — Тибериевый танк; Gun Walker — Шагающий танк; Reaper Tripod — Ликвидатор; Annihilator Tripod — Аннигилятор; Stormcrawler — Штормовой ползун; Storm Spike — Штормовой шип; Ion Conduits — Ионные проводники; Blue Shards — Синие осколки; Corrupters — Осквернители
- Heroes of the Union — Герои Союза; Rifle Infantry — Стрелки; Rocket Soldiers — Ракетчики; Grenadiers — Гренадёры; Flamethrowers — Огнемётчики; Commissars — Комиссары
- READY — ГОТОВО; ACTIVE — АКТИВНО; Decoy — Приманка; Charge Gateways — Зарядка врат; Objective completed — Цель выполнена; Objective failed — Цель провалена
- Upgrade — Улучшение; Support power — Способность поддержки; Briefing — Брифинг; Doctrine — Доктрина; Replaces — Заменяет; Can affect — Может применяться к"""

CATEGORY = {
    "ui": "This is a short UI label, button, status or term. Translate as a concise standalone Russian label. Do not add a period. If the source is ALL CAPS, keep the Russian in ALL CAPS. Prefer established in-game wording.",
    "notification": "This is a system notification sentence with placeholders. Translate as a complete natural Russian sentence. Preserve every placeholder exactly, keep the exact line breaks, and return only the sentence.",
    "unit_tooltip": "This is a unit or upgrade description for a tooltip. Translate concisely and accurately, use the glossary, preserve line breaks, bullets and placeholders, and do not add explanation.",
    "faction": "This is a faction overview with headings and bullet lists. Translate the headings and bullets naturally, preserve the layout and bullet symbols, keep lines concise, and use the glossary.",
    "mission_briefing": "This is a mission briefing. Use a serious military sci-fi tone and natural Russian. Preserve paragraph breaks, proper names and glossary terms. Translate meaning rather than word-for-word; do not omit or add information.",
    "mission_dialogue": "This is spoken in-game dialogue for mission subtitles. Translate naturally for Russian, preserve speaker names, placeholders and line breaks, and keep the original threat, irony and tone. Return only the translation.",
    "encyclopedia": "This is an encyclopedia or technical description. Translate precisely and naturally, preserve line breaks and bullet formatting, use the glossary, and avoid awkward word-for-word calques.",
}

STRICT = "Before answering, silently check that all glossary terms are used correctly, Russian grammar and punctuation are natural, all placeholders and line breaks are preserved, and no extra explanation is included."

PROMPTS = {
    "v1_generic": lambda category: GENERIC,
    "v2_glossary": lambda category: GENERIC + "\n\n" + GLOSSARY,
    "v3_specialized": lambda category: GENERIC + "\n\n" + GLOSSARY + "\n\nTask type: " + CATEGORY[category],
    "v4_specialized_strict": lambda category: GENERIC + "\n\n" + GLOSSARY + "\n\nTask type: " + CATEGORY[category] + "\n\n" + STRICT,
    "v5_refined": lambda category: REFINED.replace("{category}", CATEGORY[category]),
    "v6_refined_grammar": lambda category: REFINED_V6.replace("{category}", CATEGORY_V6[category]),
    "v7_refined_examples": lambda category: REFINED_V7.replace("{category}", CATEGORY_V7[category]),
    "v8_final": lambda category: PROMPT_FINAL.replace("{category}", CATEGORY_FINAL[category]),
    "v9_final": lambda category: PROMPT_FINAL_V9.replace("{category}", CATEGORY_V9[category]),
}

GLOSSARY_V5_EXTRA = """
Additional terms and grammar guidance:
- rank (military) — звание; will — воля; Frontal Assault — Фронтальное наступление; Units — Юниты; Powers — Способности; Upgrades — Улучшения; Bonuses — Бонусы
- Stormcrawler — Штормовой ползун; Reaper Tripod — Ликвидатор; Annihilator Tripod — Аннигилятор; Storm Spike — Штормовой шип
- Shard Walker — Тибериевый танк (plural: Тибериевые танки); Gun Walker — Шагающий танк; Blue Shards — Синие осколки; Corrupters — Осквернители; Ion Conduits — Ионные проводники; Ichor Seed — Семя ихора; Resource Conversion — Конверсия ресурсов
- Give glossary entries as dictionary forms; inflect them naturally in Russian grammar. Never leave an English glossary term untranslated.
- Translate meaning, not word-for-word; use established Russian Command & Conquer terminology and natural military sci-fi style.
"""

REFINED = GENERIC + "\n\n" + GLOSSARY + GLOSSARY_V5_EXTRA + "\n\nTask type: " + "{category}" + "\n\n" + STRICT


CATEGORY_V6 = {
    "ui": CATEGORY["ui"],
    "notification": CATEGORY["notification"] + " Rewrite placeholder sentences into natural Russian grammar; for example: 'You are now rank {0}.' -> 'Теперь ваше звание: {0}.'",
    "unit_tooltip": CATEGORY["unit_tooltip"] + " Use 'линкор' for battleship; use 'впадать в ярость' / 'бешенство' for frenzied; do not leave English unit names.",
    "faction": CATEGORY["faction"] + " Use 'Фронтальное наступление' for 'Frontal Assault', 'Бонусы' for 'Bonuses'; render cooldown reductions naturally, for example 'Сокращение перезарядки на 20%'.",
    "mission_briefing": CATEGORY["mission_briefing"] + " Use 'контроль разума' for mind control and 'линкор' for battleship. Keep terminology consistent.",
    "mission_dialogue": CATEGORY["mission_dialogue"] + " Prefer idiomatic Russian threats and taunts over literal word-for-word phrasing.",
    "encyclopedia": CATEGORY["encyclopedia"] + " For percentage stat lines use natural Russian constructions such as '+20% к скорости передвижения', '+20% к дальности', '+20% к урону'.",
}
GLOSSARY_V6_EXTRA = """
Additional terms:
- frenzied — впадать в ярость / обезумевший; frenzy — ярость, бешенство; mind control — контроль разума; battleship — линкор; cooldown — перезарядка; cooldown reduction — сокращение перезарядки
- Frontal Assault — Фронтальное наступление; Units — Юниты; Powers — Способности; Upgrades — Улучшения; Bonuses — Бонусы
- Shard Walker — Тибериевый танк; Gun Walker — Шагающий танк; Blue Shards — Синие осколки; Corrupters — Осквернители; Ion Conduits — Ионные проводники; Ichor Seed — Семя ихора; Resource Conversion — Конверсия ресурсов
- 'Your defiance is most displeasing.' can be rendered as 'Ваше неповиновение меня крайне не радует.'; 'The Overlord will have your head.' as 'Владыка отрубит вам голову.'
"""

REFINED_V6 = GENERIC + "\n\n" + GLOSSARY + GLOSSARY_V6_EXTRA + "\n\nTask type: " + "{category}" + "\n\n" + STRICT


CATEGORY_V7 = dict(CATEGORY_V6)
CATEGORY_V7["mission_briefing"] = CATEGORY["mission_briefing"] + " Use 'контроль разума' for mind control and 'линкор' for battleship. Render 'out of the picture' as 'выведен из игры'; keep terminology consistent."
CATEGORY_V7["mission_dialogue"] = CATEGORY["mission_dialogue"] + " Prefer idiomatic Russian threats and taunts. Render 'My will is eternal!' as 'Моя воля вечна!' and 'The Overlord will have your head.' as 'Владыка отрубит вам голову.'"

GLOSSARY_V7_EXTRA = GLOSSARY_V6_EXTRA + """
Idiom examples:
- 'Hawthorne out of the picture' — 'Хоторн выведен из игры'
- 'My will is eternal!' — 'Моя воля вечна!'
- 'The Overlord will have your head.' — 'Владыка отрубит вам голову.'
"""

REFINED_V7 = GENERIC + "\n\n" + GLOSSARY + GLOSSARY_V7_EXTRA + "\n\nTask type: " + "{category}" + "\n\n" + STRICT


GLOSSARY_FINAL = """Terminology (use consistently; Russian C&C terms where available):
- GDI — ГСБ; Nod — НОД; Brotherhood of Nod — Братство НОД; Scrin — Скрины (singular: скрин; adjective: скринский)
- Allies — Союзники; Soviet — Советы / советские; Soviet Union — СССР; Reaper-17 — Жнец-17; Traveler-59 — Странник-59; Black Hand — Чёрная рука; Steel Talons — Стальные когти; ZOCOM — ЗОКОМ; Marked — Отмеченные; Psi-Corps — Пси-корпус
- Kane — Кейн; Yuri — Юрий; Tanya — Таня; Einstein — Эйнштейн; Hawthorne — Хоторн; Stalin — Сталин; Cherdenko — Черденко; Romanov — Романов; Krukov — Крюков; Marinesko — Маринеско; Yegorov — Егоров
- Overlord — Владыка; Supervisor — Наблюдатель; Prodigy — Владыка Иллюзий; Mastermind — Манипулятор; Scrin Overlord — Владыка Скринов
- Tiberium — Тиберий (adjective: тибериевый); Ichor — Кровь Богов; blue ichor — синяя Кровь Богов; Ichor Seed — Семя Крови Богов; Ichor Spike — Шип Крови Богов; Chaos Gas — Газ Хаоса; Chaos Drone — Дрон Хаоса
- Overlord's Spire — Шпиль Владыки; Overlord's Wrath — Гнев Владыки; Vanquisher Battleship — Линкор «Покоритель»; Shard Walker — Тибериевый танк; Gun Walker — Шагающий танк; Reaper Tripod — Ликвидатор; Annihilator Tripod — Аннигилятор; Stormcrawler — Штормовой ползун; Storm Spike — Штормовой шип; Ion Conduits — Ионные проводники; Blue Shards — Синие осколки; Corrupters — Осквернители; Resource Conversion — Конверсия ресурсов; Frontal Assault — Фронтальное наступление
- Heroes of the Union — Герои Союза; Rifle Infantry — Стрелки; Rocket Soldiers — Ракетчики; Grenadiers — Гренадёры; Flamethrowers — Огнемётчики; Commissars — Комиссары
- READY — ГОТОВО; ACTIVE — АКТИВНО; Decoy — Приманка; Charge Gateways — Зарядка врат; Objective completed — Цель выполнена; Objective failed — Цель провалена
- rank — звание; will — воля; mind control — контроль разума; frenzied — впадать в ярость; battleship — линкор; cooldown — перезарядка; Units — Юниты; Powers — Способности; Upgrades — Улучшения; Bonuses — Бонусы; Upgrade — Улучшение; Support power — Способность поддержки; Briefing — Брифинг; Doctrine — Доктрина; Replaces — Заменяет; Can affect — Может применяться к
Give glossary entries as dictionary forms and inflect them naturally in Russian grammar. Never leave an English glossary term untranslated."""

CATEGORY_FINAL = {
    "ui": CATEGORY_V6["ui"],
    "notification": CATEGORY_V6["notification"],
    "unit_tooltip": CATEGORY_V6["unit_tooltip"],
    "faction": CATEGORY_V6["faction"],
    "mission_briefing": CATEGORY["mission_briefing"] + " Use 'контроль разума' for mind control and 'линкор' for battleship. Render 'out of the picture' as 'выведен из игры'. Avoid repeated wording and keep the text fluent.",
    "mission_dialogue": CATEGORY_V7["mission_dialogue"],
    "encyclopedia": CATEGORY_V6["encyclopedia"],
}

PROMPT_FINAL = GENERIC + "\n\n" + GLOSSARY_FINAL + "\n\nTask type: " + "{category}" + "\n\n" + STRICT


CATEGORY_V9 = dict(CATEGORY_FINAL)
CATEGORY_V9["mission_briefing"] = CATEGORY["mission_briefing"] + " Use 'контроль разума' for mind control and 'линкор' for battleship. Render 'out of the picture' as 'вне игры' (for example, 'С Хоторном, по крайней мере на данный момент, вне игры'). For 'these weapons' use 'это оружие' or 'это вооружение' rather than 'эти оружия'."
PROMPT_FINAL_V9 = GENERIC + "\n\n" + GLOSSARY_FINAL + "\n\nTask type: " + "{category}" + "\n\n" + STRICT


def call(system: str, text: str) -> dict[str, Any]:
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}],
        "stream": False,
        "think": False,
        "options": {"num_ctx": NUM_CTX, "temperature": TEMPERATURE},
    }
    req = urllib.request.Request(
        ENDPOINT + "/api/chat",
        data=json.dumps(payload, ensure_ascii=False).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opened = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    started = time.perf_counter()
    with opened.open(req, timeout=300) as response:
        obj = json.loads(response.read())
    content = (obj.get("message") or {}).get("content") or ""
    content = THINK_RE.sub("", content).strip()
    tokens = lambda s: sorted(TOKEN_RE.findall(s))
    valid = (
        tokens(text) == tokens(content)
        and text.count("\n") == content.count("\n")
        and "<think" not in content.lower()
    )
    return {
        "output": content,
        "valid": valid,
        "elapsed_s": round(time.perf_counter() - started, 3),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default="tools/ru_localization/test_cases.jsonl")
    ap.add_argument("--out", default="tools/ru_localization/experiments/results.jsonl")
    ap.add_argument("--variants", nargs="+", default=list(PROMPTS))
    ap.add_argument("--categories", nargs="+")
    args = ap.parse_args()
    cases = [json.loads(line) for line in Path(args.cases).read_text(encoding="utf-8").splitlines() if line.strip()]
    out = []
    for case in cases:
        if args.categories and case["category"] not in args.categories:
            continue
        for variant in args.variants:
            system = PROMPTS[variant](case["category"])
            result = call(system, case["source"])
            out.append({**case, "variant": variant, **result})
            print(case["id"], variant, result["valid"], result["elapsed_s"], flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with Path(args.out).open("w", encoding="utf-8") as f:
        for row in out:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"saved {len(out)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
