"""Search the paths that a proposed commit of gate G-F2.1 adds or changes for strings that must not be public.
Written by the auditor.

Inputs, all given as arguments and none of them filed with this script:
  - a JSON object of private strings: the values are loaded in code and never printed or written; a hit is reported
    by the index of the string, the form it was found in and the file;
  - a words file: one entry a line, "name<TAB>word" for a word to count (names of people, products, vendors,
    services) or "path<TAB>regular expression" for a folder pattern to report; lines starting with # are skipped.
    The words and the patterns are kept out of this script so that it names nothing itself.

Forms searched for each private string: as it is, without regard to case, with doubled backslashes, with forward
slashes, reversed, ROT13, hexadecimal, URL-encoded, UTF-16 (both byte orders), JSON \\u escapes, and base64 at its
three alignments. Also reported: e-mail addresses, carriage returns and bytes outside ASCII.

Usage: python3 -I -B privacy_scan.py PROPOSED_EXPORT CHANGED_PATHS_TXT PRIVATE_STRINGS_JSON WORDS_FILE OUT_JSON
       CHANGED_PATHS_TXT has lines "<status> <path>"; a line with a single field is taken as a path.
"""
import base64
import codecs
import json
import re
import sys
import urllib.parse
from pathlib import Path

EMAIL = rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"


def b64_cores(b: bytes):
    """Base64 of b at the three alignments, without the characters that depend on the neighbours."""
    out = []
    for k in range(3):
        e = base64.b64encode(b"\0" * k + b).rstrip(b"=")
        start = (4 * k + 2) // 3 + (1 if k else 0)
        core = e[start:len(e) - 2]
        if len(core) >= 6:
            out.append((f"base64_{k}", core))
    return out


def forms(s: str):
    out = [("plain", s.encode()), ("doubled backslashes", s.replace("\\", "\\\\").encode()),
           ("forward slashes", s.replace("\\", "/").encode()), ("reversed", s[::-1].encode()),
           ("rot13", codecs.encode(s, "rot13").encode()), ("hex", s.encode().hex().encode()),
           ("url", urllib.parse.quote(s).encode()), ("url_plus", urllib.parse.quote_plus(s).encode()),
           ("utf16le", s.encode("utf-16-le")), ("utf16be", s.encode("utf-16-be")),
           ("json_u", "".join(f"\\u{ord(c):04x}" for c in s).encode())]
    return out + b64_cores(s.encode())


def main(prop, changed, private, words, out):
    prop = Path(prop)
    paths = []
    for line in Path(changed).read_text().splitlines():
        f = line.split()
        if f:
            paths.append(f[-1])
    secrets = [str(v) for v in json.loads(Path(private).read_text()).values()]
    names, patterns = [], []
    for line in Path(words).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        kind, _, w = line.partition("\t")
        (names if kind == "name" else patterns).append(w)
    hits, name_hits, folder_hits, mails, crlf, nonascii = [], {}, {}, {}, [], {}
    for p in paths:
        f = prop / p
        if not f.is_file():
            hits.append({"file": p, "missing": True})
            continue
        data = f.read_bytes()
        low = data.lower()
        for i, s in enumerate(secrets):
            for form, b in forms(s):
                if b and b.lower() in low:
                    hits.append({"file": p, "string": i, "form": form})
        for n in names:
            c = low.count(n.lower().encode())
            if c:
                name_hits.setdefault(n, {})[p] = c
        text = data.decode("utf-8", "replace")
        for rx in patterns:
            m = re.findall(rx, text)
            if m:
                folder_hits.setdefault(p, 0)
                folder_hits[p] += len(m)
        for m in re.findall(EMAIL, data):
            mails.setdefault(p, 0)
            mails[p] += 1
        if b"\r" in data:
            crlf.append(p)
        na = sum(1 for c in text if ord(c) > 127)
        if na:
            nonascii[p] = na
    res = {"files": len(paths), "private_string_hits": hits, "names": name_hits, "folder_pattern_hits": folder_hits,
           "emails": mails, "carriage_returns": crlf, "non_ascii_characters": nonascii}
    Path(out).write_text(json.dumps(res, indent=1))
    print("files", len(paths), "| private-string hits:", len(hits),
          [(h["file"], h.get("string"), h.get("form")) for h in hits])
    print("name counts:", json.dumps({n: sum(v.values()) for n, v in name_hits.items()}))
    print("files with a name:", json.dumps(name_hits))
    print("folder pattern hits:", json.dumps(folder_hits))
    print("e-mail addresses:", json.dumps(mails), "| carriage returns:", crlf, "| non-ASCII:", json.dumps(nonascii))


if __name__ == "__main__":
    main(*sys.argv[1:6])
