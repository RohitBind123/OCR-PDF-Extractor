import re
from typing import List, Tuple, Any

Rect = Tuple[float, float, float, float]  # (x0, y0, x1, y1)


def normalize_whitespace(text: str) -> str:
    if not text:
        return ""
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("\u00A0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text)
    text = re.sub(r"\n+", " ", text).strip()
    return text


def dehyphenate(lines: List[Any]) -> str:
    if not lines:
        return ""
    out = []
    for i, line_info in enumerate(lines):
        # line_info is a tuple: (line_bbox, line_spans, line_text)
        line = line_info[2].rstrip()
        if line.endswith("-") and i < len(lines) - 1:
            out.append(line[:-1])
        else:
            out.append(line + " ")
    return normalize_whitespace("".join(out))


def is_bold_font(fontname: str) -> bool:
    name = (fontname or "").lower()
    return any(t in name for t in ["bold", "semibold", "demi", "black", "heavy"])


def in_bbox(b: Rect, r: Rect) -> bool:
    x0, y0, x1, y1 = r
    bx0, by0, bx1, by1 = b
    return (x0 >= bx0 and y0 >= by0 and x1 <= bx1 and y1 <= by1)


def rects_intersect(a: Rect, b: Rect) -> bool:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 < bx0 or bx1 < ax0 or ay1 < by0 or by1 < ay1)