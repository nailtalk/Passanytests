"""Parse the 639-question Georgia file into data/ga639.json (q, o, a, e, fig)."""
import json, re, sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
FIGS = [
 ("wheel", r"complement|color wheel|neutraliz\w* (orange|yellow|red)|cancel out"),
 ("level", r"level system|\blevels? \d|lightest|darkest"),
 ("massage", r"effleurage|petrissage|tapotement|massage"),
 ("hairshaft", r"\bcuticle layer|\bcortex|\bmedulla"),
 ("nail", r"hyponychium|nail bed|nail matrix|free edge|eponychium|lunula"),
 ("shears", r"\bshears?\b|thinning shear"),
 ("relaxer", r"relax|hydroxide|new growth"),
 ("perm", r"end paper|perm rod|fishhook|permanent wav|\bperm\b"),
 ("patch", r"patch test|predisposition|strand test"),
 ("ph", r"\bph\b|acid|alkalin"),
 ("acrylic", r"acrylic|monomer|polymer"),
 ("paraffin", r"paraffin"),
 ("wax", r"\bwax|tweez"),
 ("lash", r"\blash"),
 ("uv", r"\buva\b|\buvb\b|ultraviolet|sunburn"),
 ("agencies", r"\bosha\b|\bsds\b|\bfda\b|\bepa\b|safety data"),
 ("drape", r"drap|neck strip|\bcape\b"),
 ("forms", r"release form|intake form|consultation card|client record"),
 ("ppe", r"glove|protective eye|safety glasses"),
 ("disease", r"bacteri|virus|viral|fung|lice|scabies|impetigo|ringworm|parasit|pathogen|tinea|contagious"),
 ("noservice", r"contraindicat"),
 ("infection", r"disinfect|steriliz|autoclave|sanit|clean"),
]
cards = []
for block in re.split(r"\n(?=\d+\. )", src.strip()):
    lines = [l.rstrip() for l in block.splitlines() if l.strip()]
    m = re.match(r"(\d+)\. (.+)", lines[0])
    if not m: continue
    n, q = int(m.group(1)), m.group(2).strip()
    opts, ans, expl = [], None, ""
    for l in lines[1:]:
        om = re.match(r"\s*(✓)?\s*([A-D])\. (.+)", l)
        if om and "->" not in l:
            opts.append(om.group(3).strip())
            if om.group(1): ans = om.group(3).strip()
        elif "Giải thích:" in l:
            expl = l.split("Giải thích:", 1)[1].strip()
    assert ans and len(opts) >= 2, (n, block[:200])
    text = (q + " " + ans).lower()
    fig = next((k for k, rx in FIGS if re.search(rx, text)), None)
    d = {"id": f"g{n:03d}", "q": q, "o": opts, "a": ans, "e": expl, "src": f"GA #{n}"}
    if fig: d["fig"] = fig
    cards.append(d)
out = pathlib.Path(__file__).parent / "ga639.json"
out.write_text(json.dumps(cards, ensure_ascii=False))
print(len(cards), "cards;", sum(1 for c in cards if "fig" in c), "with pictures;", out.stat().st_size // 1024, "KB")
