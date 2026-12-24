"""Build card shards from source texts. No text is written or altered beyond
mechanical cleanup (markup, page markers, footnote numbers) and splitting."""
import json, os, re, random, sys
import xml.etree.ElementTree as ET

SRC, OUT = sys.argv[1], sys.argv[2]
DATA = os.path.join(OUT, "data")
os.makedirs(DATA, exist_ok=True)
SHARD = 250
manifest = []

AR_LET = "\u0621-\u064A\u064B-\u0652\u0670"

def words(s): return len(s.split())

def split_long(p, mx):
    w = p.split()
    if len(w) <= mx: return [p]
    out, cur = [], []
    for tok in w:
        cur.append(tok)
        if len(cur) >= mx * 0.6 and re.search(r"[.!?؟!:؛]$", tok) or len(cur) >= mx:
            out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) < mx * 0.25: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out

def chunk(paras, target, mx, whole_under=None):
    """Group paragraphs into parts of roughly `target` words, never above `mx`.
    If whole_under is set and the whole text is shorter than it, don't split at all."""
    if whole_under and sum(map(words, paras)) < whole_under:
        return [paras]
    pieces = [x for p in paras for x in split_long(p, mx)]
    parts, cur, n = [], [], 0
    for p in pieces:
        k = words(p)
        if cur and n + k > mx or cur and n >= target:
            parts.append(cur); cur, n = [], 0
        cur.append(p); n += k
    if cur:
        if parts and n < target * 0.3 and sum(map(words, parts[-1])) + n <= mx * 1.15:
            parts[-1].extend(cur)
        else: parts.append(cur)
    return parts

def emit(sid, meta, items, shuffle=False, target=None, mx=None, whole_under=None):
    """items: list of dicts {t, paras, r, u}; each becomes 1+ cards (serial parts)."""
    lang = meta["lang"]
    if target is None or mx is None:
        target, mx = (110, 170) if lang == "ar" else (190, 270)
    cards = []
    for g, it in enumerate(items):
        parts = chunk(it["paras"], target, mx, whole_under)
        if it.get("maxparts"): parts = parts[: it["maxparts"]]
        for i, p in enumerate(parts):
            c = {"t": it["t"], "p": p, "r": it.get("r", ""), "g": g, "pi": i + 1, "pn": len(parts)}
            if it.get("u"): c["u"] = it["u"]
            if it.get("x"): c["x"] = 1
            if it.get("e") and i == 0: c["e"] = it["e"]
            cards.append(c)
    if shuffle:
        # shuffle whole groups, keep parts in order
        groups = {}
        for c in cards: groups.setdefault(c["g"], []).append(c)
        keys = list(groups); random.Random(7).shuffle(keys)
        cards = [c for k in keys for c in groups[k]]
    n = 0
    for s in range(0, len(cards), SHARD):
        txt = json.dumps(cards[s:s + SHARD], ensure_ascii=False, separators=(",", ":")).replace("\ufffd", "")
        open(os.path.join(DATA, f"{sid}-{n}.json"), "w", encoding="utf-8").write(txt)
        n += 1
    manifest.append(dict(meta, id=sid, count=len(cards), shards=n))
    print(f"{sid}: {len(items)} items -> {len(cards)} cards, {n} shards")

# ---------- OpenITI ----------
def openiti_lines(path):
    txt = open(path, encoding="utf-8").read()
    txt = txt.split("#META#Header#End#", 1)[1]
    txt = re.sub(r"\n~~", " ", txt)
    txt = re.sub(r"PageV\d+P\d+", " ", txt)
    txt = re.sub(r"\bms\d+\b", " ", txt)
    return [l.rstrip() for l in txt.split("\n")]

def clean_ar(s):
    s = s.replace("@QB@", "﴿").replace("@QE@", "﴾").replace("{", "﴿").replace("}", "﴾")
    s = re.sub(rf"(?<=[{AR_LET}\"”»)\]!.؟])\d{{1,2}}(?=[\s.,،؛:!؟)\]\"]|$)", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def page_ref(raw_line_block):
    m = re.search(r"PageV(\d+)P(\d+)", raw_line_block)
    return m

def sections(path, heading_is_text, start_title=None, stop_title=None):
    raw = open(path, encoding="utf-8").read().split("#META#Header#End#", 1)[1]
    lines = openiti_lines(path)
    secs, cur, started = [], None, start_title is None
    for l in lines:
        if l.startswith("### |"):
            h = clean_ar(l[5:])
            if not h or re.fullmatch(r"[\d/ \-.]+", h) or h.startswith("...."):
                continue
            if stop_title and h.startswith(stop_title): break
            if not started:
                if h.startswith(start_title): started = True
                else: continue
            cur = {"t": h, "paras": [h] if heading_is_text else []}
            secs.append(cur)
        elif l.startswith("# ") and cur is not None:
            p = clean_ar(l[2:])
            if not p or p in ("فصل:", "فصل", "(فصل)"): continue
            if heading_is_text and len(cur["paras"]) == 1 and cur["paras"][0] == cur["t"]:
                cur["paras"][0] = cur["t"] + " " + p  # heading is the opening of the text
            else:
                cur["paras"].append(p)
    for s in secs:
        if heading_is_text: s["t"] = " ".join(s["t"].split()[:8])
    return [s for s in secs if sum(map(words, s["paras"])) >= 12]

A = os.path.join(SRC, "ara")
emit("fawaid", dict(cat="fawaid", lang="ar", title="الفوائد", author="ابن قيم الجوزية (ت ٧٥١هـ)",
     url="https://shamela.ws/book/6832", src="OpenITI · Shamela 6832"),
     sections(f"{A}/fawaid.txt", True))
emit("sayd", dict(cat="fawaid", lang="ar", title="صيد الخاطر", author="ابن الجوزي (ت ٥٩٧هـ)",
     url="https://shamela.ws/book/12028", src="OpenITI · Shamela 12028"),
     sections(f"{A}/sayd.txt", False, start_title="المواعظ والسامع", stop_title="الفهارس"))
emit("wabil", dict(cat="fawaid", lang="ar", title="الوابل الصيب من الكلم الطيب", author="ابن قيم الجوزية (ت ٧٥١هـ)",
     url="https://shamela.ws/book/216", src="OpenITI · Shamela 216"),
     sections(f"{A}/wabil.txt", False))

# Siyar: biographies start at "$ N name"
ISNAD = re.compile(r"(حدثنا|أخبرنا|أنبأنا|حدثني|أخبرني|أنبأني|نبأنا|أخبرناه|أنبأناه)")
def siyar():
    raw = open(f"{A}/siyar.txt", encoding="utf-8").read().split("#META#Header#End#", 1)[1]
    raw = re.sub(r"\n~~", " ", raw)
    bios, cur, vol, page = [], None, 1, 1
    for l in raw.split("\n"):
        if not l.startswith("# "): continue
        body = l[2:]
        # split on biography markers inside the line
        segs = re.split(r"\$ (\d+) ", body)
        for i, seg in enumerate(segs):
            if i % 2 == 1: continue
            if i > 0:
                # seg begins with the name, up to end of line
                cur = {"t": clean_ar(re.sub(r"PageV\d+P\d+|\bms\d+\b", "", seg))[:80], "paras": [], "vol": vol, "page": page}
                bios.append(cur); continue
            m = list(re.finditer(r"PageV(\d+)P(\d+)", seg))
            text = clean_ar(re.sub(r"PageV\d+P\d+|\bms\d+\b", " ", seg))
            if cur is not None and text:
                if len(ISNAD.findall(text)) >= 3: cur["skip"] = True
                else: cur["paras"].append(text)
            if m: vol, page = int(m[-1].group(1)), int(m[-1].group(2))
    items = []
    for b in bios:
        if sum(map(words, b["paras"])) < 40: continue
        items.append({"t": b["t"], "paras": b["paras"], "r": f"ج{b['vol']} ص{b['page']}", "maxparts": 6, "x": 1})
    return items
emit("siyar", dict(cat="salaf", lang="ar", title="سير أعلام النبلاء", author="الذهبي (ت ٧٤٨هـ)",
     url="https://shamela.ws/book/10906", src="OpenITI · JK000151", note="Excerpts: narration chains skipped, up to 6 parts per biography"),
     siyar())

# ---------- Hadith ----------
H = os.path.join(SRC, "hadith")
def hadith(book, slug, maxlen=None):
    d = json.load(open(f"{H}/{book}.json"))
    eng_path = f"{H}/eng-{book}.json"
    eng_by_n = {}
    if os.path.exists(eng_path):
        for h in json.load(open(eng_path))["hadiths"]:
            n = h.get("arabicnumber") or h["hadithnumber"]
            t = re.sub(r"\s+", " ", h["text"]).strip()
            if t: eng_by_n[int(n) if float(n).is_integer() else n] = t
    seen, items = set(), []
    for h in d["hadiths"]:
        t = re.sub(r"\s+", " ", h["text"].replace("\u200f", "")).strip()
        if not t or t in seen: continue
        bare = re.sub(r"[\u064B-\u0652\u0670]", "", t)
        if book != "nawawi" and not (re.match(r"(حدثنا|حدثني|أخبرنا|أخبرني)", bare) and "صلى الله عليه وسلم" in bare): continue
        if maxlen and len(t) > maxlen: continue
        seen.add(t)
        n = h.get("arabicnumber") or h["hadithnumber"]
        n = int(n) if float(n).is_integer() else n
        it = {"t": "", "paras": [t], "r": f"#{n}", "u": f"https://sunnah.com/{slug}:{n}"}
        if n in eng_by_n: it["e"] = eng_by_n[n]
        items.append(it)
    return items
emit("nawawi", dict(cat="hadith", lang="ar", title="الأربعون النووية", author="النووي (ت ٦٧٦هـ)", url="https://sunnah.com/nawawi40", src="fawazahmed0/hadith-api", etr="eng-nawawi (Unlicense/public domain)"), hadith("nawawi", "nawawi40"))
emit("bukhari", dict(cat="hadith", lang="ar", title="صحيح البخاري", author="البخاري (ت ٢٥٦هـ)", url="https://sunnah.com/bukhari", src="fawazahmed0/hadith-api", grade="صحيح", etr="Muhsin Khan (eng-bukhari, Unlicense/public domain)"), hadith("bukhari", "bukhari", 650), shuffle=True)
emit("muslim", dict(cat="hadith", lang="ar", title="صحيح مسلم", author="مسلم (ت ٢٦١هـ)", url="https://sunnah.com/muslim", src="fawazahmed0/hadith-api", grade="صحيح", etr="eng-muslim (Unlicense/public domain)"), hadith("muslim", "muslim", 650), shuffle=True)

# ---------- Standard Ebooks ----------
NS = {"x": "http://www.w3.org/1999/xhtml"}
EPUB = "{http://www.idpf.org/2007/ops}type"
def ptext(el):
    out = []
    def walk(e):
        if e.get(EPUB, "") == "noteref": 
            if e.tail: out.append(e.tail)
            return
        if e.tag.endswith("br"): out.append(" ")
        if e.text: out.append(e.text)
        for ch in e: walk(ch)
        if e.tail: out.append(e.tail)
    if el.text: out.append(el.text)
    for ch in el: walk(ch)
    s = "".join(out).replace("\u2060", "")
    return re.sub(r"\s+", " ", s).strip()

def xhtml_paras(path):
    root = ET.parse(path).getroot()
    body = root.find("x:body", NS)
    title = (root.find(".//x:title", NS).text or "").strip()
    paras = []
    for p in body.iter():
        if p.tag == f"{{{NS['x']}}}p" and p.get(EPUB, "") != "subtitle":
            t = ptext(p)
            if t: paras.append(t)
    return title, paras

def se_dir(repo): return os.path.join(SRC, "se", repo, "src/epub/text")
SKIP = {"colophon.xhtml", "imprint.xhtml", "titlepage.xhtml", "uncopyright.xhtml", "endnotes.xhtml", "halftitlepage.xhtml", "dedication.xhtml", "epigraph.xhtml", "loi.xhtml", "toc.xhtml", "introduction.xhtml", "preface.xhtml", "foreword.xhtml"}

def spine(repo):
    opf = open(os.path.join(SRC, "se", repo, "src/epub/content.opf"), encoding="utf-8").read()
    ids = re.findall(r'<itemref idref="([^"]+)"', opf)
    href = dict(re.findall(r'<item href="text/([^"]+)" id="([^"]+)"', opf))
    href = {v: k for k, v in href.items()} if href else {}
    if not href:
        href = {i: h for h, i in re.findall(r'<item[^>]*href="text/([^"]+)"[^>]*id="([^"]+)"', opf)}
    return [href[i] for i in ids if i in href and href[i] not in SKIP]

# Pieces that aren't short stories, checked by hand and excluded (not a story: real-person tribute/obituary).
NONFICTION_TITLES = {"Bill Nye"}

def stories(repo, author_url):
    items = []
    for f in spine(repo):
        t, paras = xhtml_paras(os.path.join(se_dir(repo), f))
        if t in NONFICTION_TITLES: continue
        n = sum(map(words, paras))
        if n < 300: continue
        items.append({"t": t, "paras": paras, "n": n, "u": author_url})
    random.Random(3).shuffle(items)
    items.sort(key=lambda x: x["n"] > 4000)  # shorter stories first, stable otherwise
    return items

FICTION_TARGET, FICTION_MX, FICTION_WHOLE = 500, 650, 1000
emit("chekhov", dict(cat="stories", lang="en", title="Short Fiction", author="Anton Chekhov (tr. Constance Garnett)", url="https://standardebooks.org/ebooks/anton-chekhov/short-fiction/constance-garnett", src="Standard Ebooks · public domain"),
     stories("anton-chekhov_short-fiction_constance-garnett", None), target=FICTION_TARGET, mx=FICTION_MX, whole_under=FICTION_WHOLE)
emit("ohenry", dict(cat="stories", lang="en", title="Short Fiction", author="O. Henry", url="https://standardebooks.org/ebooks/o-henry/short-fiction", src="Standard Ebooks · public domain"),
     stories("o-henry_short-fiction", None), target=FICTION_TARGET, mx=FICTION_MX, whole_under=FICTION_WHOLE)

def meditations():
    repo = "marcus-aurelius_meditations_george-long"; items = []
    for f in spine(repo):
        t, paras = xhtml_paras(os.path.join(se_dir(repo), f))
        for i, p in enumerate(paras, 1):
            if words(p) >= 8: items.append({"t": f"{t}, {i}", "paras": [p]})
    return items
emit("meditations", dict(cat="discipline", lang="en", title="Meditations", author="Marcus Aurelius (tr. George Long)", url="https://standardebooks.org/ebooks/marcus-aurelius/meditations/george-long", src="Standard Ebooks · public domain"), meditations())

def enchiridion():
    repo = "epictetus_short-works_george-long"
    root = ET.parse(os.path.join(se_dir(repo), "the-enchiridion.xhtml")).getroot()
    items = []
    for sec in root.iter(f"{{{NS['x']}}}section"):
        h = sec.find("x:h3", NS)
        paras = [ptext(p) for p in sec.findall("x:p", NS)]
        paras = [p for p in paras if p]
        if paras: items.append({"t": f"Enchiridion {h.text if h is not None else ''}".strip(), "paras": paras})
    return items
emit("enchiridion", dict(cat="discipline", lang="en", title="The Enchiridion", author="Epictetus (tr. George Long)", url="https://standardebooks.org/ebooks/epictetus/short-works/george-long", src="Standard Ebooks · public domain"), enchiridion())

def seneca():
    repo = "seneca_dialogues_aubrey-stewart"; items = []
    order = ["on-the-shortness-of-life.xhtml", "on-providence.xhtml", "on-the-firmness-of-the-wise-person.xhtml", "on-peace-of-mind.xhtml", "on-a-happy-life.xhtml", "on-anger.xhtml", "on-leisure.xhtml"]
    for f in order:
        t, paras = xhtml_paras(os.path.join(se_dir(repo), f))
        items.append({"t": t, "paras": paras})
    return items
emit("seneca", dict(cat="discipline", lang="en", title="Dialogues", author="Seneca (tr. Aubrey Stewart)", url="https://standardebooks.org/ebooks/seneca/dialogues/aubrey-stewart", src="Standard Ebooks · public domain"), seneca())

json.dump({"built": __import__("datetime").date.today().isoformat(), "sources": manifest},
          open(os.path.join(DATA, "manifest.json"), "w"), ensure_ascii=False, indent=1)
