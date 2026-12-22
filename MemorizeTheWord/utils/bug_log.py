# -*- coding: utf-8 -*-
import os
import re
import threading

BUG_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "bug.txt"
)
_lock = threading.Lock()


def is_bug_message(text) -> bool:
    """'Bb matn', 'bb matn', 'BB matn' yoki faqat 'Bb' bo'lsa True"""
    t = (text or "").strip().lower()
    return t == "bb" or t.startswith("bb ")


def _read_bugs():
    if not os.path.exists(BUG_FILE):
        return []
    bugs = []
    with open(BUG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^\d+\.\s*(.*)$", line)
            bugs.append(m.group(1) if m else line)
    return bugs


def _write_bugs(bugs):
    with open(BUG_FILE, "w", encoding="utf-8") as f:
        for i, b in enumerate(bugs, 1):
            f.write(f"{i}. {b}\n")


def save_bug(text):
    body = " ".join(text.strip()[2:].split())  # "Bb" (2 belgi) ni olib tashlaydi
    if not body:
        return None
    with _lock:
        bugs = _read_bugs()
        bugs.append(body)
        _write_bugs(bugs)
        return len(bugs)


def list_bugs() -> str:
    with _lock:
        bugs = _read_bugs()
    if not bugs:
        return "📭 Bug ro'yxati bo'sh"
    text = f"🐞 Bug ro'yxati ({len(bugs)} ta):\n\n"
    text += "\n".join(f"{i}. {b}" for i, b in enumerate(bugs, 1))
    return text[:4000]


def delete_bugs(arg: str):
    nums = re.findall(r"\d+", arg)
    if not nums:
        return 0, "❌ Raqam kiriting. Masalan: Bb del 3 yoki Bb del 1,3,5"
    to_delete = {int(n) for n in nums}
    with _lock:
        bugs = _read_bugs()
        valid = {n for n in to_delete if 1 <= n <= len(bugs)}
        if not valid:
            return 0, f"❌ Bunday raqam yo'q (jami {len(bugs)} ta bug bor)"
        bugs = [b for i, b in enumerate(bugs, 1) if i not in valid]
        _write_bugs(bugs)
    return len(valid), None


def clear_bugs() -> int:
    with _lock:
        count = len(_read_bugs())
        _write_bugs([])
    return count


def parse_command(text: str):
    """'Bb del 3' -> ('del', '3'), 'Bb list' -> ('list', ''). Oddiy bug matni -> (None, None)"""
    body = text.strip()[2:].strip()
    parts = body.split(None, 1)
    if not parts:
        return None, None
    cmd = parts[0].lower()
    if cmd in ("del", "clear", "list", "file"):
        return cmd, (parts[1] if len(parts) > 1 else "")
    return None, None