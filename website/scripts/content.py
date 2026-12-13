"""Writes src/generated/content.json: the skills, the Blueprint, phases, sources, install panels and releases.

Everything the site shows comes from the repository at build time, parsed with scripts/kit.py's own readers, so a
count on the page can't disagree with the files. Exits non-zero when a Blueprint dependency names an unknown item.
Standard library only. Run from anywhere: python website/scripts/content.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import kit  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "src" / "generated" / "content.json"
ICONS = Path(__file__).resolve().parents[1] / "public" / "agent-icons"
SKILL_ORDER = kit.SKILL_ORDER  # lifecycle order, as the coordinator runs them


def numbers(cell):
    return [int(n) for n in re.findall(r"\d+", cell)]


def ids(cell):
    return re.findall(r"[A-Z]+-\d+", cell)


def first_sentence(text):
    return re.split(r"(?<=\.)\s", text, maxsplit=1)[0]


def skills(items):
    out = []
    for slug in SKILL_ORDER:
        folder = kit.SKILLS / slug
        meta, body = kit.frontmatter(folder / "SKILL.md")
        md = meta.get("metadata", {}) if isinstance(meta.get("metadata"), dict) else {}
        text = kit.read(folder / "SKILL.md")
        sub = dict(re.findall(r'(?m)^\s+([a-z-]+):\s*"?([^"\n]+)"?$', text.split("\n---", 1)[0]))
        desc = meta["description"]
        refs = sorted(p.stem for p in (folder / "references").glob("*.md"))
        owned = [i["id"] for i in items if i["skill"] == slug]
        out.append({
            "slug": slug, "name": meta["name"], "description": desc, "summary": first_sentence(desc),
            # A sentence ends at a full stop followed by a space or the end, so "testing...)" stays inside it.
            "useWhen": next(iter(re.findall(r"(Use when.*?\.)(?=\s|$)", desc)), ""),
            "notFor": next(iter(re.findall(r"((?:Not for|Don't start).*?\.)(?=\s|$)", desc)), ""),
            "version": sub.get("version", md.get("version", "")), "riskTier": sub.get("risk-tier", ""),
            "reviewBy": sub.get("review-by", ""), "license": meta.get("license", ""),
            "compatibility": meta.get("compatibility", ""), "items": owned,
            "areas": sorted({i.split("-")[0] for i in owned}, key=kit.PREFIXES.index),
            "references": refs, "body": body.strip(),
        })
    return out


def blueprint():
    text = kit.read(kit.BLUEPRINT)
    rows, areas = kit.checklist_rows(text), []
    details = kit.domain_sections(text)
    for heading in dict.fromkeys(h for h, _, _ in rows.values()):
        code = re.search(r"\((\w+)\)$", heading).group(1)
        areas.append({"code": code, "name": re.sub(r"^\d+ |\s*\(\w+\)$", "", heading), "owner": kit.PREFIX_OWNER[code],
                      "detailTitle": details[code].splitlines()[0].lstrip("# ").strip()})
    items = []
    for item_id, (heading, _, c) in rows.items():
        items.append({"id": item_id, "area": item_id.split("-")[0], "statement": c[1], "tag": c[2], "tier": c[3],
                      "phase": c[4], "dependsOn": ids(c[5]), "sources": numbers(c[6]), "skill": kit.owner(item_id)})
    known = {i["id"] for i in items}
    dangling = [(i["id"], d) for i in items for d in i["dependsOn"] if d not in known]
    if dangling:
        sys.exit(f"content: unknown dependency IDs {dangling}")
    for i in items:
        i["requiredBy"] = [j["id"] for j in items if i["id"] in j["dependsOn"]]
    for a in areas:
        a["count"] = sum(i["area"] == a["code"] for i in items)
    return items, areas


def phases():
    text = kit.read(kit.SKILLS / "averforge" / "references" / "phases.md")
    out = []
    for name, extra, goal, gate in re.findall(r"(?m)^\| \*\*(P\d [^*]+)\*\*\s*([^|]*)\| ([^|]+) \| [^|]+ \| (.+) \|$",
                                              text):
        out.append({"id": name[:2], "name": name[3:].strip(), "duration": extra.strip(" ()"), "goal": goal.strip(),
                    "gate": re.sub(r"\*\*", "", gate).strip()})
    return out


def sources():
    text = kit.read(kit.SKILLS / "averforge" / "references" / "sources.md")
    return [{"n": int(n), "text": t.strip(), "url": u}
            for n, t, u in re.findall(r"(?m)^(\d+)\. (.+?)\s*<(https?://[^>]+)>\s*$", text)]


def agent_icon(agent_id):
    """{viewBox, fillRule, paths} from public/agent-icons/<id>.svg, or None. Only path data is kept, so the site draws
    the icon itself (no copied markup, no style attributes for the CSP to block); any other drawing element fails."""
    f = ICONS / f"{agent_id}.svg"
    if not f.exists():
        return None
    svg = f.read_text(encoding="utf-8")
    root = re.match(r"\s*<svg([^>]*)>", svg)
    view = re.search(r'viewBox="([^"]+)"', root.group(1) if root else "")
    body = re.sub(r"<title>.*?</title>|<defs>.*?</defs>", "", svg[root.end():] if root else "", flags=re.S)
    tags = {t for t in re.findall(r"<([a-zA-Z]+)", body)}
    if not view or tags - {"path", "g"} or re.search(r"<g[^>]*\b(?:transform|fill|opacity)=", body):
        sys.exit(f"{f.relative_to(ROOT)}: an agent icon may hold only plain <path> shapes in a viewBox")
    return {"viewBox": view.group(1), "fillRule": "evenodd" if 'fill-rule="evenodd"' in root.group(1) else "nonzero",
            "paths": re.findall(r'<path[^>]*\sd="([^"]+)"', body)}


def install(version):
    panels = {}
    for a in kit.agent_matrix():
        p = panels.setdefault(a["site"], {"id": a["site"], "agents": []})
        p["agents"].append({"id": a["id"], "name": a["name"], "status": a["status"],
                            "install": a["install"].replace("{tag}", f"v{version}"), "skills": a["skills"],
                            "hook": a["hook"], "icon": agent_icon(a["id"])})
    return list(panels.values())


def releases():
    text = kit.read(kit.ROOT / "CHANGELOG.md")
    out = []
    for version, date, body in re.findall(r"(?ms)^## \[(\d+\.\d+\.\d+)\] \((\d{4}-\d{2}-\d{2})\)\n(.*?)(?=^## )", text):
        out.append({"version": version, "date": date,
                    # What changed, by area: not the upgrade notes or the folded-in 1.x sections' titles.
                    "headings": [h for h in re.findall(r"(?m)^### (.+)$", body)
                                 if h != "Upgrading" and not h.startswith("Also in ")]})
    return out


def check_story():
    """The "How it works" story names only real skills, and its stations are exactly the ten knowledge skills."""
    story = json.loads((Path(__file__).resolve().parents[1] / "src" / "content" / "how-it-works.json").read_text("utf-8"))
    real = set(kit.SKILL_ORDER)
    ends = {step[k] for scene in story["scenes"] for step in scene["steps"] for k in ("from", "to") if k in step}
    named = (ends - {"you"}) | {st["skill"] for st in story["stations"]}
    if named - real:
        sys.exit(f"content: how-it-works.json names unknown skills {sorted(named - real)}")
    if sorted(st["skill"] for st in story["stations"]) != sorted(real - {kit.SKILL_ORDER[0]}):
        sys.exit("content: how-it-works.json stations must be the ten knowledge skills, once each")


def main():
    check_story()
    items, areas = blueprint()
    skill_list = skills(items)
    version = skill_list[0]["version"]
    data = {
        "version": version, "repository": "https://github.com/gujurialekha/averforge",
        "skills": skill_list, "items": items, "areas": areas, "phases": phases(), "sources": sources(),
        "install": install(version), "releases": releases(),
        "agentCount": len(kit.agent_matrix()), "roleCount": len(list(kit.AGENTS.glob("*.md"))),
    }
    counts = {k: len(data[k]) for k in ("skills", "items", "areas", "phases", "sources", "install", "releases")}
    for k in ("skills", "items", "areas", "phases", "sources"):
        if not counts[k]:
            sys.exit(f"content: no {k} found; has a source file changed format?")
    if sum(len(s["items"]) for s in skill_list) != len(items):
        sys.exit("content: some Blueprint items have no owning skill")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("content: " + ", ".join(f"{v} {k}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
