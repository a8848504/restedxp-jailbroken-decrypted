"""Register the shipped files with RXPGuides and compare the two routes line by line."""
from collections import Counter
from pathlib import Path
import hashlib
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
package = root / "RXPDecryptedGuides"
locales = "enUS deDE esES esMX frFR itIT koKR ptBR ruRU zhCN zhTW".split()
original_hash = "816fe4f898665b2a65040edac6357a3e5a8713c2465ccc0de5b4dc72e393ce5d"
toc = (package / "RXPDecryptedGuides.toc").read_text()
headers = {"name", "next", "somname", "displayname", "group", "subgroup"}
units = {".target", ".mob", ".unitscan"}


def files_for(locale):
    files = []
    for line in toc.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        m = re.fullmatch(r"(.+?\.lua) \[AllowLoadTextLocale ([a-zA-Z,]+)\]", line)
        assert m, f"Unexpected TOC syntax {line!r}"
        if locale in m[2].split(","):
            files.append(package / m[1])
    assert len(files) == 1 and files[0].is_file(), (locale, files)
    return files


def parts(line):
    body, condition, selector = line.partition("<<")
    cmd, indicator, prose = body.partition(">>")
    if not indicator and cmd.startswith(("+", "*", "-")):
        cmd, indicator, prose = cmd[:1], cmd[:1], cmd[1:]
    return cmd.rstrip(), indicator, prose, condition + selector.rstrip()


def route_shapes(lines, aliases=None):
    aliases = aliases or {}
    routes = []
    guide = None
    for line in lines:
        if line == "RXPGuides.RegisterGuide([[":
            guide = {}
            routes.append(guide)
        if line.startswith(("#group ", "#name ", "#next ")):
            key, value = line[1:].split(" ", 1)
            value = value.split("<<")[0].strip()
            if key == "next":
                guide.setdefault(key, []).extend(x.strip() for x in value.split(";"))
            else:
                guide[key] = value
    index = {(g["group"], g["name"]): i for i, g in enumerate(routes)}
    edges = []
    for i, g in enumerate(routes):
        for dest in g.get("next", []):
            if not dest:
                continue
            group, slash, name = dest.rpartition("\\")
            name = aliases.get((g["group"], g["name"], name), name)
            edges.append((i, index.get((group if slash else g["group"], name))))
    return routes, edges, len(index)


def structure(en, cn):
    assert len(en) == len(cn), "Line/step structure changed"
    for i, (a, b) in enumerate(zip(en, cn), 1):
        ac, ai, at, af = parts(a)
        bc, bi, bt, bf = parts(b)
        assert ai == bi and af == bf, f"Changed condition or instruction boundary on line {i}"
        op = ac.split(maxsplit=1)[0] if ac else ""
        if op.lstrip("#") in headers and op.startswith("#"):
            assert bc.startswith(op + " "), (i, ac, bc)
        elif op in units:
            assert bc.startswith(op + " "), (i, ac, bc)
            assert ac.startswith(op + " +") == bc.startswith(op + " +"), (i, ac, bc)
            assert ac.count(";") == bc.count(";"), (i, ac, bc)
            assert re.findall(r"::\d+", ac) == re.findall(r"::\d+", bc), (i, ac, bc)
        elif op == ".timer":
            assert ac.split(",", 1)[0] == bc.split(",", 1)[0], (i, ac, bc)
        else:
            assert ac == bc, f"Changed gameplay command on line {i}: {ac!r} -> {bc!r}"
        for token in (r"\|T[^|]*?\|t", r"::\d+", r"%[A-Z_]+%"):
            assert Counter(re.findall(token, at)) == Counter(re.findall(token, bt)), (i, token, at, bt)
        assert not re.search(r"(?<![A-Za-z])X\d+(?![A-Za-z])", bt), (i, bt)
        assert bool(at.strip()) == bool(bt.strip()), (i, at, bt)
    er, ee, eu = route_shapes(en, {
        ("RestedXP Alliance Mage", "22-26 Wetlands Mage AoE", "26-31 Duskwood Mage AoE"): "26-31 Duskwood Part 2 Mage AoE",
        ("RestedXP Forever Dungeon Guide (H)", "37-38 Dustwallow Marsh", "Razorfen Downs"): "38-38 Razorfen Downs",
    })
    cr, ce, cu = route_shapes(cn)
    assert len(er) == len(cr) == 198 and eu == cu, "Route name collision or missing chapter"
    assert ee == ce, "A next-chapter reference no longer resolves to the same chapter"
    assert all(target is not None for _, target in ce), "Dangling next-chapter reference"
    print(f"PASS: {len(cn):,} lines, 198 chapters, {len(ee)} next-chapter choices, identical action arguments and selectors")


def starter_destinations(folder, companion):
    routes, _, _ = route_shapes(companion)
    index = {(g["group"], g["name"]): i for i, g in enumerate(routes)}
    targets = set()
    for path in folder.rglob("*.lua"):
        group = None
        for line in path.read_text().splitlines():
            field, _, value = line.partition(" ")
            value = value.partition("<<")[0].strip()
            if field == "#group":
                group = value
            if field == "#next":
                for choice in value.split(";"):
                    prefix, slash, name = choice.strip().rpartition("\\")
                    key = (prefix if slash else group, name)
                    if key in index:
                        targets.add(index[key])
    return targets


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 tests/verify.py /path/to/RXPGuides /path/to/lua5.1")
    rxp, lua = Path(sys.argv[1]), sys.argv[2]
    assert (rxp / "GuideLoader.lua").is_file()
    assert "## Dependencies: RXPGuides" in toc and "16001" in toc.splitlines()[0]
    en = files_for("enUS")[0].read_text().rstrip("\n").splitlines()
    cn = files_for("zhCN")[0].read_text().rstrip("\n").splitlines()
    structure(en, cn)
    starter_en = starter_destinations(rxp / "Guides/forever", en)
    starter_cn = starter_destinations(rxp / "lang/Guides-zhCN/forever", cn)
    assert len(starter_en) == 7 and starter_en == starter_cn, "Starter routes lead to different chapters"
    print("PASS: all seven chapter entry points from the bundled starter guides resolve in zhCN")
    for locale in locales:
        result = subprocess.run(
            [lua, str(root / "tests/registration.lua"), str(rxp), locale, *map(str, files_for(locale))],
            check=True, capture_output=True,
        )
        assert not result.stderr, result.stderr.decode()
        assert result.stdout.count(b"\0") == 198, f"Wrong guide count on {locale}"
        if locale == "zhCN":
            assert "法森的守望".encode() in result.stdout and "大地先知法森".encode() in result.stdout
        else:
            assert hashlib.sha256(result.stdout).hexdigest() == original_hash, locale
    print("PASS: 198 guides per locale in RXPGuides; zhCN selects Chinese, the other 10 locales match the English snapshot")


if __name__ == "__main__":
    main()
