"""Read-only lint for ASCII DXF group pairs."""
import argparse
import json
from pathlib import Path


def audit(raw):
    lines = raw.decode("utf-8-sig", errors="replace").splitlines()
    if len(lines) % 2 or raw.startswith(b"AutoCAD Binary"):
        raise ValueError("Expected text DXF with complete pairs")
    pairs = [(int(c), v.strip()) for c, v in zip(lines[::2], lines[1::2])]
    if not pairs or pairs[-1] != (0, "EOF"):
        raise ValueError("Missing EOF")
    issues = []
    section = None
    seen = False
    units = None
    starts = [i for i, p in enumerate(pairs) if p[0] == 0]
    for i, end in zip(starts, starts[1:]):
        kind = pairs[i][1]
        fields = pairs[i+1:end]
        data = dict(fields)
        if kind == "SECTION":
            if section or not fields or fields[0][0] != 2:
                raise ValueError("Invalid SECTION")
            section = fields[0][1]
            seen |= section == "ENTITIES"
            if section == "HEADER":
                for j, pair in enumerate(fields[:-1]):
                    if pair == (9, "$INSUNITS") and fields[j+1][0] == 70:
                        units = fields[j+1][1]
            continue
        if kind == "ENDSEC":
            section = None
            continue
        if section not in ("ENTITIES", "BLOCKS", "TABLES"):
            continue
        rules = []
        if 420 in data or 430 in data:
            rules.append("NON_ACI_COLOR")
        if kind in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF"):
            value = "".join(v for c, v in fields if c in (1, 3))
            if not value or "??" in value or "\ufffd" in value:
                rules.append("REVIEW_TEXT")
        if kind == "LINE":
            a = tuple(float(data.get(c, 0)) for c in (10, 20, 30))
            b = tuple(float(data.get(c, 0)) for c in (11, 21, 31))
            if a == b:
                rules.append("ZERO_LENGTH")
        for rule in rules:
            issues.append(dict(rule=rule, line=i*2+1, entity=kind, handle=data.get(5)))
    if not seen or section:
        raise ValueError("Missing ENTITIES or ENDSEC")
    if units != "4":
        issues.append(dict(rule="CHECK_MM", insunits=units))
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    status = 0
    for path in parser.parse_args().files:
        try:
            result = audit(path.read_bytes())
            print(json.dumps(dict(file=path.name, issues=result)))
            status = max(status, int(bool(result)))
        except (OSError, ValueError) as error:
            print(json.dumps(dict(file=path.name, error=str(error))))
            status = 2
    raise SystemExit(status)
