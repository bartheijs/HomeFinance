#!/usr/bin/env python3
"""Bouwt de video van HomeFinance: per feature een scène met een grote kop en een uitsnede van het scherm.

Gebruik (vanuit de repo):
    python3 docs/video/bouw-video.py <schermafbeeldingen> <werkmap>

<schermafbeeldingen> bevat de PNG's uit SCENES (`live-*.png`, 2880×1800). Die zijn gemaakt van de app met
voorbeelddata (`swift run HomeFinance --voorbeeld`, venster 1440×900 op een retina-scherm, `screencapture -l`).
Nooit de eigen administratie gebruiken.

Nodig: de premium neurale stem Pieter (via `tools/spreek.swift`, met de `swift`-interpreter), ffmpeg en
Google Chrome (headless, voor de scènebeelden en de ondertitels).
Schrijft docs/video/homefinance-uitleg.mp4, .srt en script.md.
"""
import html, json, re, subprocess, sys
from pathlib import Path

SHOTS = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
HERE = Path(__file__).resolve().parent
CARDS = HERE / "kaarten"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H, FPS, XF = 1920, 1200, 30, 0.4     # uitvoer, beelden per seconde, duur overgang
PAD_IN, PAD_OUT = 0.6, 1.4              # stilte voor en na de stem per scène
SHOT_W = 2880                           # breedte van de schermafbeeldingen in pixels
AREA_W, AREA_H, AREA_TOP = 1760, 690, 280   # vak voor de uitsnede in het beeld

# Stem: Pieter (premium, neuraal: com.apple.ttsbundle.gryphon-neural_Pieter_nl-NL_premium). `say` kent hem niet en valt
# dan stil terug op een andere stem; daarom via AVSpeechSynthesizer in tools/spreek.swift. Normaal tempo.
VOICE = "Pieter"
SPEAKER = HERE / "tools" / "spreek.swift"

# Per scène: (onderdeel, kop in beeld, beeld, tekst van de stem).
# Beeld is "kaart:<naam>" (kaarten/<naam>.html) of een lijst uitsneden (bestand, x, y, breedte, hoogte) in pixels
# van de schermafbeelding; meerdere uitsneden komen naast elkaar.
SCENES = [
    ("", "", "kaart:titel",
     "HomeFinance. Controle op je inkomsten, uitgaven en spaardoelen."),
    ("Transacties", "Elke transactie in één klik", [("live-nakijken.png", 500, 452, 1460, 346), ("live-nakijken.png", 2075, 400, 770, 820)],
     "Importeer het bestand van je bank, en deel elke transactie in met één klik. "
     "Met Voortaan zo indelen onthoudt de app je keuze."),
    ("Tags", "Een etiket op je uitgaven", [("live-tags.png", 500, 225, 1400, 430)],
     "Zet een etiket op uitgaven, zoals tanken. Met Krijg ik terug zie je wat er nog terugkomt."),
    ("Posten", "Vaste lasten in de gaten", [("live-grid.png", 500, 290, 410, 720), ("live-grid.png", 2265, 290, 420, 720)],
     "Je vaste inkomsten en uitgaven per maand. Je ziet meteen wat al binnen of betaald is, en wat te laat is."),
    ("Potjes", "Elk potje een eigen doel", [("live-potjes.png", 500, 130, 1540, 725)],
     "Verdeel je spaargeld in potjes, elk met een eigen bestemming. Zo weet je precies waar je geld voor is."),
    ("Spaardoelen", "Sparen naar een datum",
     [("live-spaardoel.png", 2016, 940, 820, 400), ("live-vooruitblik.png", 2016, 980, 820, 720)],
     "Kies een bedrag en een datum. De app rekent uit wat er per maand bij moet, en de vooruitblik laat zien waar "
     "je uitkomt."),
    ("Automatisch sparen", "Sparen gaat vanzelf", [("live-sparen.png", 488, 280, 532, 120), ("live-sparen.png", 1066, 505, 440, 600),
      ("live-sparen.png", 2500, 505, 310, 600)],
     "Een vaste overboeking per maand, automatisch verdeeld over je potjes. Zo groeit elk potje vanzelf."),
    ("Dashboard", "Wat kun je nog uitgeven?", [("live-dashboard.png", 470, 290, 1100, 560)],
     "In één oogopslag zie je wat je deze maand nog kunt uitgeven, met de rekensom erbij."),
    ("Te doen", "Niets vergeten", [("live-tedoen.png", 490, 230, 1560, 430)],
     "Te doen laat zien wat er nog moet gebeuren, zoals iets overboeken of geld dat nog terug moet komen."),
    ("", "", "kaart:eind",
     "HomeFinance: overzicht over je geld, op je eigen Mac."),
]


def run(*cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def chrome_png(src: Path, out: Path, transparent=False, scale=1):
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
            f"--force-device-scale-factor={scale}", f"--window-size={W},{H}", "--virtual-time-budget=1500",
            f"--screenshot={out}"]
    if transparent:
        args.append("--default-background-color=00000000")
    run(*args, src.as_uri(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def scene_page(kicker: str, title: str, crops, out: Path):
    """Een beeld met kop en de uitsneden naast elkaar, zo groot als in het vak past."""
    gap = 40
    raw_w = sum(c[3] for c in crops)
    raw_h = max(c[4] for c in crops)
    s = min((AREA_W - gap * (len(crops) - 1)) / raw_w, AREA_H / raw_h, 1.3)
    pieces = "".join(
        f'<div class="p" style="width:{w * s:.0f}px;height:{h * s:.0f}px;background-image:url(\'{(SHOTS / f).as_uri()}\');'
        f'background-size:{SHOT_W * s:.0f}px auto;background-position:{-x * s:.0f}px {-y * s:.0f}px"></div>'
        for f, x, y, w, h in crops)
    page = WORK / "scene.html"
    page.write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#eef1ee;
font-family:-apple-system,"SF Pro Display",Helvetica,sans-serif}}
.k{{position:absolute;left:0;right:0;top:70px;text-align:center;font-size:30px;font-weight:600;color:#2f6b4f;
letter-spacing:2px;text-transform:uppercase}}
.t{{position:absolute;left:0;right:0;top:118px;text-align:center;font-size:88px;font-weight:700;color:#1d2b24;
letter-spacing:-1px}}
.a{{position:absolute;left:{(W - AREA_W) // 2}px;top:{AREA_TOP}px;width:{AREA_W}px;height:{AREA_H}px;display:flex;
gap:{gap}px;align-items:flex-start;justify-content:center}}
.p{{border-radius:16px;box-shadow:0 18px 50px rgba(0,0,0,.18),0 0 0 1px rgba(0,0,0,.06);background-color:#fff;
background-repeat:no-repeat}}
</style></head><body><div class="k">{html.escape(kicker)}</div><div class="t">{html.escape(title)}</div>
<div class="a">{pieces}</div></body></html>""", encoding="utf-8")
    chrome_png(page, out, scale=2)


def chunks(text: str):
    """Ondertitelregels: per zin, lange zinnen geknipt bij een komma."""
    out = []
    for s in re.split(r"(?<=[.?!])\s+", text.strip()):
        while len(s) > 80:
            cut = max((m.end() for m in re.finditer(r"[,:]\s", s) if m.end() <= 80), default=0)
            if cut == 0:
                cut = s.rfind(" ", 0, 80) + 1
            out.append(s[:cut].strip())
            s = s[cut:].strip()
        out.append(s)
    return out


def subtitle_png(line: str, out: Path):
    page = WORK / "sub.html"
    page.write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;background:transparent;font-family:-apple-system,Helvetica,sans-serif}}
.b{{position:absolute;left:50%;bottom:44px;transform:translateX(-50%);max-width:1500px;background:rgba(20,28,24,.84);
color:#fff;border-radius:16px;padding:14px 32px 16px;text-align:center;font-size:38px;line-height:1.3}}
</style></head><body><div class="b">{html.escape(line)}</div></body></html>""", encoding="utf-8")
    chrome_png(page, out, transparent=True)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    for f in CARDS.iterdir():
        (WORK / f.name).write_bytes(f.read_bytes())
    segments, srt, script = [], [], []
    start = 0.0
    for i, (kicker, title, image, text) in enumerate(SCENES):
        img = WORK / f"beeld{i:02}.png"
        if isinstance(image, str):
            chrome_png(WORK / f"{image[6:]}.html", img, scale=2)
        else:
            scene_page(kicker, title, image, img)
        # Stem
        audio, wav = WORK / f"s{i:02}.caf", WORK / f"s{i:02}.wav"
        said = subprocess.run(["swift", str(SPEAKER), VOICE, text, str(audio)], capture_output=True, text=True)
        if not said.stdout.startswith("klaar"):
            sys.exit(f"stem {VOICE} niet beschikbaar: {said.stdout}{said.stderr}")
        run("ffmpeg", "-y", "-v", "error", "-i", str(audio), "-af",
            f"adelay={int(PAD_IN * 1000)}:all=1,apad=pad_dur={PAD_OUT},aresample=48000", "-ac", "2", str(wav))
        voice = duration(audio)
        dur = PAD_IN + voice + PAD_OUT
        # Ondertitels: tijd per regel naar verhouding van het aantal tekens
        lines = chunks(text)
        total = sum(len(l) for l in lines)
        t, overlays = PAD_IN, []
        for j, line in enumerate(lines):
            d = voice * len(line) / total
            png = WORK / f"sub{i:02}_{j}.png"
            subtitle_png(line, png)
            overlays.append((png, t, t + d))
            srt.append((start + t, start + t + d, line))
            t += d
        # Segment: rustige zoom + ondertitels
        frames = int(round(dur * FPS))
        vf = [f"[0:v]scale={W * 2}:{H * 2},setsar=1,"
              f"zoompan=z='1+0.035*on/{frames}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.55':d={frames}:s={W}x{H}:fps={FPS}[v0]"]
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(img)]
        for k, (png, a, b) in enumerate(overlays):
            inputs += ["-i", str(png)]
            vf.append(f"[v{k}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
        seg = WORK / f"seg{i:02}.mp4"
        run("ffmpeg", "-y", "-v", "error", *inputs, "-i", str(wav), "-filter_complex", ";".join(vf),
            "-map", f"[v{len(overlays)}]", "-map", f"{len(overlays) + 1}:a", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", str(seg))
        segments.append((seg, dur))
        name = kicker or ("Titel" if i == 0 else "Eindkaart")
        script.append((name, title, image, text, dur, start))
        start += dur - XF
        print(f"scène {i}: {dur:.1f} s  {name}")

    # Aan elkaar met een korte overgang
    inputs, vf, af = [], [], []
    for seg, _ in segments:
        inputs += ["-i", str(seg)]
    offset, vprev, aprev = 0.0, "[0:v]", "[0:a]"
    for k in range(1, len(segments)):
        offset += segments[k - 1][1] - XF
        vf.append(f"{vprev}[{k}:v]xfade=transition=fade:duration={XF}:offset={offset:.3f}[x{k}]")
        af.append(f"{aprev}[{k}:a]acrossfade=d={XF}[y{k}]")
        vprev, aprev = f"[x{k}]", f"[y{k}]"
    final = HERE / "homefinance-uitleg.mp4"
    run("ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(vf + af), "-map", vprev, "-map", aprev,
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", str(final))

    (HERE / "homefinance-uitleg.srt").write_text(
        "\n".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{l}\n" for n, (a, b, l) in enumerate(srt, 1)),
        encoding="utf-8")
    words = sum(len(s[3].split()) for s in script)
    md = ["# Video HomeFinance: script", "",
          "Snelle uitleg van de features, per feature één korte scène met een kop in beeld en een uitsnede van het "
          "scherm. Alle beelden zijn voorbeelddata (het verzonnen gezin Ouder 1, Ouder 2, Kind 1, Kind 2).", "",
          f"- Lengte: {duration(final):.0f} s, {words} woorden.",
          "- Stem: de premium neurale stem Pieter (`com.apple.ttsbundle.gryphon-neural_Pieter_nl-NL_premium`), "
          "normaal tempo. `say` kent deze stem niet (en valt dan stil terug op een andere stem); per scène aangeroepen "
          "met de `swift`-interpreter:",
          "  `swift docs/video/tools/spreek.swift Pieter \"<tekst>\" <uitvoer>.caf`",
          "- Beelden: de app met voorbeelddata (`--voorbeeld`), venster 1440×900 op een retina-scherm.",
          "- Opnieuw bouwen: zie de kop van `bouw-video.py`.", ""]
    for name, title, image, text, dur, at in script:
        if isinstance(image, str):
            beeld = f"kaart `{image[6:]}`"
        else:
            beeld = "uitsnede van " + " en ".join(sorted({f"`{c[0]}`" for c in image}))
        kop = f" · kop: \"{title}\"" if title else ""
        md += [f"## {name}", "", f"*{srt_time(at)[3:8]} · {dur:.0f} s · {beeld}{kop}*", "", text, ""]
    (HERE / "script.md").write_text("\n".join(md), encoding="utf-8")
    print(f"klaar: {final}  ({duration(final):.1f} s, {words} woorden)")


if __name__ == "__main__":
    main()
