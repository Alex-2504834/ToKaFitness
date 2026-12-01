import re
from html import escape
from markupsafe import Markup


def formatPost(value):
    pattern = re.compile(r"(\*\*[^*\n]+\*\*|__[^_\n]+__|~~[^~\n]+~~|\*[^*\n]+\*)")
    tags = {"**": "strong", "__": "u", "~~": "s", "*": "em"}
    parts = []
    for line in value.splitlines():
        result = []
        for part in pattern.split(line):
            if pattern.fullmatch(part):
                marker = part[:2] if part[:2] in tags else part[:1]
                tag = tags[marker]
                result.append(f"<{tag}>{escape(part[len(marker):-len(marker)])}</{tag}>")
            else:
                result.append(escape(part))
        parts.append("".join(result))
    return Markup("<br>".join(parts))


imageMarker = re.compile(r"\[image:([1-9][0-9]{0,2})\]")


def splitPost(body, images):
    parts = []
    start = 0
    for match in imageMarker.finditer(body):
        position = int(match.group(1))
        if position not in images:
            continue
        if match.start() > start:
            parts.append({"text": body[start:match.start()]})
        parts.append({"position": position, "alt": images[position]})
        start = match.end()
    if start < len(body):
        parts.append({"text": body[start:]})
    return parts
