#!/usr/bin/env python3
"""Flag authoring language that leaked into product UI copy. Python 3.10+, stdlib only.

Reads JSON string values, plain text, Markdown and HTML text. Does not parse JSX/TSX source:
scan message files or rendered page text instead. Exit 0 = no findings, 1 = findings, 2 = usage error.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PATTERNS: dict[str, list[str]] = {
    "negation": [
        r"(이|가) 아닙니다", r"것은 아닙니다", r"것이 아닙니다",
        r"(복잡한|어려운|번거로운) [^.。!?\n]{0,12}(필요 ?없|필요하지 않)",
        r"(걱정|고민)(할 필요|하지 않)", r"아니라 [^.。!?\n]{0,30}(입니다|이에요|예요)",
        r"뿐만 아니라", r"그 이상(입니다|이에요)",
        r"(?i)\bnot just\b", r"(?i)\bisn'?t just\b", r"(?i)\bno more\b",
        r"(?i)\bwithout the (hassle|complexity|headache)\b", r"(?i)\bno (complicated|complex)\b",
        r"(?i)\bit'?s not [^.!?\n]{1,40}, it'?s\b",
    ],
    "tech": [
        r"(을|를) (사용|활용)(한|하여|해)", r"(으)?로 구현(된|했)", r"기술(을|로|이) (적용|활용)",
        r"\b(React|Next\.js|Tailwind|TypeScript|JavaScript|Vue|Svelte|SSR|API|LLM|GPT)\b",
        r"컴포넌트", r"렌더링",
        r"(?i)\bbuilt with\b", r"(?i)\bpowered by\b", r"(?i)\busing (react|tailwind|ai|machine learning)\b",
    ],
    "intent": [
        r"위해 (배치|설계|디자인|구성)(되었|했|된)", r"사용자 경험", r"직관적", r"원활한", r"혁신적",
        r"강력한", r"차세대", r"스마트한",
        r"(?i)\bseamless(ly)?\b", r"(?i)\bintuitive\b", r"(?i)\bdesigned to\b", r"(?i)\buser experience\b",
        r"(?i)\bcutting[- ]edge\b", r"(?i)\bpowerful\b", r"(?i)\bnext[- ]gen(eration)?\b",
    ],
    "placeholder": [
        r"\bTODO\b", r"\bFIXME\b", r"(?i)\blorem\b", r"(?i)\bipsum\b", r"(?i)\bplaceholder\b",
        r"\bMock\b", r"(?i)\bmock data\b", r"여기에 (표시|들어갑|입력)", r"(?i)\bsample text\b",
        r"\b(John|Jane) (Doe|Smith)\b", r"\bSarah Johnson\b", r"\bMichael Chen\b", r"\bMaria Garcia\b",
        r"홍길동", r"김철수",
    ],
}


class _TextOnly(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        for name, value in attrs:
            if name in ("alt", "title", "placeholder", "aria-label") and value:
                self.parts.append(value)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def json_strings(value, where: str = "$"):
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from json_strings(item, f"{where}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from json_strings(item, f"{where}[{index}]")


def units(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix == ".json":
        return list(json_strings(json.loads(text)))
    if suffix in (".html", ".htm"):
        parser = _TextOnly()
        parser.feed(text)
        joined = html.unescape("\n".join(parser.parts))
        return [(f"text:{n}", line) for n, line in enumerate(joined.splitlines(), 1) if line.strip()]
    if suffix in (".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte"):
        raise ValueError(f"{path}: source files are not parsed; scan message files or rendered text")
    return [(f"line:{n}", line) for n, line in enumerate(text.splitlines(), 1) if line.strip()]


def check(items, skip: set[str], allow: list[str]):
    compiled = {cat: [re.compile(p) for p in pats] for cat, pats in PATTERNS.items() if cat not in skip}
    for where, text in items:
        if any(phrase in text for phrase in allow):
            continue
        for category, regexes in compiled.items():
            for regex in regexes:
                match = regex.search(text)
                if match:
                    yield where, category, match.group(0), text.strip()
                    break


def selftest() -> int:
    flagged = [
        ("negation", "복잡한 절차는 필요하지 않습니다"), ("negation", "단순한 메모 앱이 아닙니다"),
        ("negation", "This is not just a notes app"), ("tech", "React와 Tailwind를 사용한 대시보드"),
        ("tech", "Powered by AI"), ("intent", "신뢰감을 주기 위해 배치되었습니다"),
        ("intent", "A seamless, intuitive experience"), ("placeholder", "TODO: 문구 확정"),
        ("placeholder", "John Doe"), ("placeholder", "데이터가 여기에 표시됩니다"),
    ]
    clean = ["저장되지 않았습니다. 다시 시도하세요.", "이메일", "비밀번호는 8자 이상이어야 합니다.",
             "Not saved. Try again.", "Create account", "기록이 없습니다. 첫 작업을 추가하세요."]
    failures = []
    for category, text in flagged:
        hits = list(check([("t", text)], set(), []))
        if not hits or hits[0][1] != category:
            failures.append(f"missed {category}: {text!r} -> {hits}")
    for text in clean:
        hits = list(check([("t", text)], set(), []))
        if hits:
            failures.append(f"false positive: {text!r} -> {hits}")
    if list(check([("t", "복잡한 절차는 필요하지 않습니다")], set(), ["필요하지 않습니다"])):
        failures.append("allow list ignored")
    if list(check([("t", "React로 만든 도구")], {"tech"}, [])):
        failures.append("--skip tech ignored")
    total = len(flagged) + len(clean) + 2
    if failures:
        print("\n".join(failures))
        print(f"SELFTEST {total - len(failures)}/{total} passed")
        return 1
    print(f"SELFTEST {total}/{total} passed")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--skip", action="append", default=[], choices=sorted(PATTERNS),
                        help="Drop a category, for example tech for developer-facing products.")
    parser.add_argument("--allow", type=Path, help="File with one allowed phrase per line.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.files:
        parser.error("give files to scan or --selftest")
    allow = []
    if args.allow:
        allow = [line.strip() for line in args.allow.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.startswith("#")]
    findings = 0
    try:
        for path in args.files:
            for where, category, matched, text in check(units(path), set(args.skip), allow):
                findings += 1
                print(f"{path}:{where}: [{category}] '{matched}' in: {text[:160]}")
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(f"{findings} finding(s)", file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
