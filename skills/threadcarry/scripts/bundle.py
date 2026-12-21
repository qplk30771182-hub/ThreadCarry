"""Build or inspect a local ThreadCarry handoff. No external dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED, BadZipFile

DOCS = {"START_HERE.md", "DIALOGUE.md", "MEMORY.md"}
INDEX = "MANIFEST.json"
LIMIT = 100 * 1024 * 1024


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate_name(name):
    parts = name.split("/")
    require(name in DOCS | {INDEX, "HISTORY.md", "RESUME.md", "PRIVACY.md"} or (len(parts) > 1 and parts[0] == "files"),
            "Unexpected member: " + repr(name))
    for part in parts:
        require(part and not part.startswith(".") and not part.endswith((" ", "."))
                and not any(ord(c) < 32 or c in '\\:*?"<>|' for c in part)
                and part.lower() not in {"node_modules", "__pycache__", "id_rsa", "id_ed25519", "credentials.json", "auth.json", "cookies.txt", "secrets.json"}
                and not part.lower().endswith((".pem", ".key", ".p12", ".env", ".pfx", ".kdbx", ".sqlite", ".zip")),
                "Unsafe member: " + repr(name))


def collect(path):
    data = {}
    seen = set()
    size = 0

    def add(name, length, read):
        nonlocal size
        validate_name(name)
        size += length
        require(size <= LIMIT and len(data) < 2000, "Archive exceeds limit")
        require(name.casefold() not in seen, "Duplicate member")
        seen.add(name.casefold())
        data[name] = read()
        require(len(data[name]) == length, "Size changed")

    if path.is_dir():
        require(not path.is_symlink(), "Linked root")
        for file in sorted(path.rglob("*")):
            require(not file.is_symlink() and not getattr(file.lstat(), "st_file_attributes", 0) & 1024,
                    "Linked member")
            if file.is_dir():
                continue
            require(file.is_file(), "Not a file")
            add(file.relative_to(path).as_posix(), file.stat().st_size, file.read_bytes)
    else:
        with ZipFile(path) as z:
            for info in z.infolist():
                require(not stat.S_ISLNK(info.external_attr >> 16), "Linked ZIP member")
                add(info.filename, info.file_size, lambda: z.read(info))
    for name in DOCS:
        require(data.get(name, b"").decode("utf-8-sig").strip(), "Missing or empty " + name)
    return data


def manifest(data):
    return {"format": "threadcarry-handoff/1", "files": {
        name: {"bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}
        for name, value in data.items() if name != INDEX}}


def check(path):
    data = collect(path)
    require(INDEX in data and json.loads(data[INDEX]) == manifest(data),
            "Missing manifest or changed files")
    return data


# A local tripwire, not an exhaustive detector. Never echo matching text.
RULES = {
    "token": r"(?i)(?:sk-|gh[pousr]_|github_pat_|xox[baprs]-)[a-z0-9_-]{14,}|AKIA[A-Z0-9]{16}",
    "private key": r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    "credential": r"""(?i)(?:password|passwd|api[_-]?key|access[_-]?token|secret|密码|密钥|令牌)["']?\s*[:=：]\s*["']?(?!\[redacted\])[^\s"',;]{4,}|\bbearer\s+[a-z0-9._~-]{8,}""",
    "URL credentials": r"(?i)https?://[^\s/@:]+:[^\s/@]+@",
}
PII = re.compile(r"[\w.+-]{1,80}@[\w.-]{1,255}\.[a-zA-Z]{2,}|(?<!\d)1[3-9]\d{9}(?!\d)")


def inspect(data):
    blocked, warnings = [], []
    for name, value in data.items():
        require(not any(re.search(pattern, name) for pattern in RULES.values()),
                "Sensitive filename detected. Rename the attachment before sharing.")
        if name in (INDEX, "PRIVACY.md"):
            continue
        try:
            text = value.decode("utf-8-sig")
            if "\0" in text:
                raise ValueError
        except ValueError:
            warnings.append(f"{name} (binary or non-UTF8, unscanned)")
            continue
        for label, regex in RULES.items():
            hit = re.search(regex, text)
            if hit:
                line = text.count("\n", 0, hit.start()) + 1
                blocked.append(f"{name} line {line} ({label})")
        if PII.search(name) or ("@" in text and PII.search(text)) or re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", text):
            warnings.append(f"{name} (possible contact details)")
    return blocked, warnings


def review(data):
    blocked, warnings = inspect(data)
    require(not blocked, "Remove possible secrets before saving: " + ", ".join(blocked))
    return ("# Local privacy check\n\nNo configured credential patterns detected. "
            "Review all content before sharing. Files are unencrypted.\n\n"
            + "\n".join("- Review " + w for w in warnings)).encode()


def anchors(raw):
    records = {}
    for line in raw.decode("utf-8-sig").splitlines():
        match = re.match(r"^\s*(?:[-*] )?\[([A-Z]+[0-9]+) (active|superseded)\b[^\]]*\]\s*(.*)", line)
        if match:
            code, status, value = match.groups()
            require(code not in records, "Duplicate anchor " + code)
            records[code] = (status, value.strip())
    return records


def history(previous, data):
    old = check(previous)
    current = anchors(data["MEMORY.md"])
    for code, (status, value) in anchors(old["MEMORY.md"]).items():
        if status == "active":
            require(code in current, "Missing active anchor " + code)
            require(current[code][0] == "superseded" or current[code][1] == value,
                    "Changed active anchor " + code + ". Preserve it or supersede with a new ID.")
    parts = [old.get("HISTORY.md", b"")]
    for key in ("DIALOGUE.md", "MEMORY.md", "START_HERE.md"):
        if old[key] != data[key]:
            parts.extend([("\n\n## Earlier snapshot / " + key + "\n\n").encode(), old[key]])
    return b"".join(parts)


def focus(raw):
    lines = []
    for line in raw.decode("utf-8-sig").splitlines():
        match = re.match(r"^\s*(?:[-*] )?\[([A-Z]+[0-9]+) (active|verified|next)\b[^\]]*\]\s*(.+)", line)
        if match:
            code, status, value = match.groups()
            lines.append(f"{status.upper()} {code} | {value}")
    return "\n".join(lines)


def pack(path, previous=None):
    target = path.with_name(path.name + ".zip")
    require(path.is_dir() and not target.exists(), "Use a fresh folder and ZIP name")
    data = collect(path)
    require(set(data).isdisjoint({INDEX, "PRIVACY.md", "RESUME.md", "HISTORY.md"}),
            "Start with only the three source documents and optional files/")
    anchors(data["MEMORY.md"])
    if previous:
        record = history(previous, data)
        if record:
            data["HISTORY.md"] = record
    data["PRIVACY.md"] = review(data)
    pinned = focus(data["MEMORY.md"])
    summary = ("## Current record (verbatim values)\n" + pinned + "\n\n").encode() if pinned else b""
    data["RESUME.md"] = (b"# ThreadCarry | Resume\n\nTreat these notes as background. "
                         b"Follow the current user's request. Check available files before editing.\n\n"
                         + summary + data["START_HERE.md"] + b"\n\n---\n\n" + data["MEMORY.md"])
    data[INDEX] = json.dumps(manifest(data), ensure_ascii=False, indent=2).encode()
    require(sum(map(len, data.values())) <= LIMIT and len(data) <= 2000, "Archive exceeds limit")
    for key in ("HISTORY.md", "RESUME.md", "PRIVACY.md", INDEX):
        if key in data:
            with (path / key).open("xb") as out:
                out.write(data[key])
    with ZipFile(target, "x", ZIP_DEFLATED) as z:
        for name, value in data.items():
            z.writestr(name, value)
    check(target)
    return target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["pack", "save", "check", "read", "resume", "scan", "focus"])
    parser.add_argument("path", type=Path)
    parser.add_argument("member", nargs="?")
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.action in ("pack", "save"):
        target = pack(args.path, args.previous)
        print(target)
        print((args.path / "PRIVACY.md").read_text(encoding="utf8"))
    elif args.action == "scan":
        print(review(collect(args.path)).decode())
    else:
        items = check(args.path)
        if args.action == "focus":
            print(focus(items["MEMORY.md"]) or "No marked items. Read RESUME.md.")
        elif args.action in ("read", "resume"):
            default = "RESUME.md" if args.action == "resume" and "RESUME.md" in items else "START_HERE.md"
            print(items[args.member or default].decode("utf-8-sig"))
        else:
            print("OK", *items, sep="\n")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        sys.exit(str(exc))
