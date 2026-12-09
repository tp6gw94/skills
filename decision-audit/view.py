import argparse
import curses
import json
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path


CONTROLS = dict.fromkeys([*range(0, 10), *range(11, 32), *range(127, 160)], " ")


@dataclass(frozen=True)
class Finding:
    topic: str
    title: str
    fields: tuple[tuple[str, str], ...]


def read_report(path):
    report = json.loads(path.read_text(encoding="utf-8"))
    topics = [(topic["title"], topic["findings"], False) for topic in report["topics"]]
    if report["unverified"]:
        topics.append(("未確認的事項", report["unverified"], True))
    groups = []
    for topic, items, unverified in topics:
        findings = []
        for item in items:
            if unverified:
                fields = [("缺少的證據", item["missing"])]
            else:
                fields = [("提案的影響" if item.get("proposed") else "影響", item["effect"])]
                fields.extend((label, item[key]) for key, label in (
                    ("observed", "實際觀察"), ("rationale", "當時記錄的理由")
                ) if key in item)
            if item.get("evidence"):
                fields.append(("來源", "\n".join(item["evidence"])))
            findings.append(Finding(topic.translate(CONTROLS), item["title"].translate(CONTROLS),
                                    tuple((label, value.translate(CONTROLS)) for label, value in fields)))
        if findings:
            groups.append(findings)
    return report["scope"].translate(CONTROLS), groups


def cell_width(char):
    if unicodedata.category(char) in {"Mn", "Me", "Cf"}:
        return 0
    return 2 if unicodedata.east_asian_width(char) in {"F", "W"} else 1


def prefix_length(text, columns):
    for index, char in enumerate(text):
        columns -= cell_width(char)
        if columns < 0:
            return index
    return len(text)


def clip(text, columns):
    if prefix_length(text, columns) == len(text):
        return text
    return text[:prefix_length(text, columns - 1)] + "…"


def wrap(text, columns):
    for line in text.split("\n"):
        while (end := prefix_length(line, columns)) < len(line):
            boundary = line.rfind(" ", 0, end + 1)
            if boundary > columns // 2 and line[boundary + 1:boundary + 2].isascii():
                end = boundary
            yield line[:end].rstrip()
            line = line[end:].lstrip()
        yield line


def detail_lines(finding, scope, columns):
    lines = [(line, curses.A_BOLD) for line in wrap(finding.title, columns)]
    for label, value in (*finding.fields, ("報告範圍", scope)):
        lines.extend((("", 0), (label, curses.A_BOLD)))
        lines.extend((line, 0) for line in wrap(value, columns))
    return lines


def view(screen, scope, groups):
    if curses.has_colors() and (curses.tigetstr("op") or curses.tigetstr("oc")):
        curses.use_default_colors()
    curses.set_escdelay(25)
    curses.curs_set(0)
    findings, rows, starts = [], [], []
    for group in groups:
        rows.append((" ".join(group[0].topic.split()), None))
        for finding in group:
            starts.append(len(rows))
            rows.append(("  " + " ".join(finding.title.split()), len(findings)))
            findings.append(finding)

    selected = detail_top = list_top = 0
    while True:
        height, width = screen.getmaxyx()
        screen.erase()
        if height < 8 or width < 40:
            screen.addstr(0, 0, clip("請放大終端視窗到至少 40 × 8。Q 離開。", width - 1))
        elif not findings:
            screen.addstr(0, 0, "決策稽核", curses.A_BOLD)
            screen.addstr(2, 0, "這份報告沒有可查看的項目。")
            screen.addstr(height - 1, 0, "Q 離開")
        else:
            left = min(48, width // 3)
            right = width - left - 3
            content_height = height - 3
            active = findings[selected]
            detail = detail_lines(active, scope, right)
            detail_max = max(0, len(detail) - content_height)
            detail_top = min(detail_top, detail_max)
            header = clip(f"{active.topic}  ·  {selected + 1}/{len(findings)}", right)
            screen.addstr(0, 0, "決策稽核", curses.A_BOLD)
            screen.addstr(0, left + 2, header, curses.A_BOLD)
            screen.hline(1, 0, curses.ACS_HLINE, width - 1)
            screen.vline(2, left, curses.ACS_VLINE, content_height)

            current_row = starts[selected]
            list_top = min(list_top, max(0, len(rows) - content_height), current_row)
            list_top = max(list_top, current_row - content_height + 1)
            for y, (label, index) in enumerate(rows[list_top:list_top + content_height], 2):
                attr = curses.A_BOLD if index is None or index == selected else 0
                if index == selected:
                    label = ">" + label[1:]
                screen.addstr(y, 0, clip(label, left), attr)
            for y, (line, attr) in enumerate(detail[detail_top:detail_top + content_height], 2):
                screen.addstr(y, left + 2, line, attr)
            footer = "j/k 切換  d/u 捲動明細  q 離開"
            if detail_max:
                footer += f"  ·  {detail_top + 1}–{min(detail_top + content_height, len(detail))}/{len(detail)} 行"
            screen.addstr(height - 1, 0, clip(footer, width - 1))

        screen.refresh()
        key = screen.getch()
        if key in (ord("q"), ord("Q"), 27):
            return
        if not findings or height < 8 or width < 40:
            continue
        if key in (curses.KEY_NPAGE, ord("d")):
            detail_top = min(detail_top + content_height, detail_max)
            continue
        if key in (curses.KEY_PPAGE, ord("u")):
            detail_top = max(detail_top - content_height, 0)
            continue
        next_selection = selected
        if key in (curses.KEY_DOWN, ord("j")):
            next_selection = min(selected + 1, len(findings) - 1)
        elif key in (curses.KEY_UP, ord("k")):
            next_selection = max(selected - 1, 0)
        elif key == curses.KEY_END:
            next_selection = len(findings) - 1
        elif key == curses.KEY_HOME:
            next_selection = 0
        if next_selection != selected:
            selected, detail_top = next_selection, 0


def main():
    parser = argparse.ArgumentParser(description="Open a decision audit in a two-pane terminal view.")
    parser.add_argument("report", type=Path, help="path to a decision audit JSON report")
    path = parser.parse_args().report
    try:
        scope, groups = read_report(path)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"無法讀取決策稽核報告 {str(path)!r}：{error}\n")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        parser.exit(1, "請在互動式終端中開啟這份報告。\n")
    try:
        curses.wrapper(view, scope, groups)
    except curses.error as error:
        parser.exit(1, f"無法顯示終端介面：{error}\n")


if __name__ == "__main__":
    main()
