import pathlib, re, sys

writing = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../writing")
readme = pathlib.Path(__file__).parent / "profile" / "README.md"

GROUPS = [
    ("Journal articles", ["Journal article"]),
    ("Conference papers", ["Conference paper", "Conference abstract"]),
    ("Workshop papers", ["Workshop paper"]),
    ("Theses", ["PhD thesis", "Master's thesis"]),
    ("Technical reports", ["Technical report"]),
]


def sections(text):
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1].strip() for i in range(3, len(parts) - 1, 2)}


def parse(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    venue, _, year = next(l[3:].strip() for l in lines if l.startswith("## ")).rpartition(" - ")
    s = sections(text)
    links = dict((n.lower(), u) for n, u in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", s.get("urls", "")))
    return {"title": title.rstrip("."), "venue": venue.strip(), "year": year.strip(), "type": s.get("type", ""),
            "url": links.get("doi") or links.get("source") or next(iter(links.values()), ""),
            "notes": " ".join(s.get("notes", "").split())}


def item(p):
    title = f'[{p["title"]}]({p["url"]})' if p["url"] else p["title"]
    note = f' ({p["notes"].rstrip(".")})' if p["notes"] else ""
    return f'- {title}. {p["venue"]}, {p["year"]}{note}'


pubs = sorted((parse(f) for f in writing.glob("publications/*.md")), key=lambda p: (p["year"], p["title"]), reverse=True)
out = ["<!-- publications:start -->"]
for heading, types in GROUPS:
    group = [p for p in pubs if p["type"] in types]
    if group:
        out += ["", f"<details>", f"<summary>{heading} ({len(group)})</summary>", "", *map(item, group), "", "</details>"]
out += ["", "<!-- publications:end -->"]
src = readme.read_text(encoding="utf-8")
readme.write_text(re.sub(r"<!-- publications:start -->.*?<!-- publications:end -->", lambda _: "\n".join(out), src, flags=re.S), encoding="utf-8")
print(f"{len(pubs)} publications")
