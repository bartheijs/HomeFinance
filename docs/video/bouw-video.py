#!/usr/bin/env python3
"""Bouwt de uitlegvideo van HomeFinance uit schermafbeeldingen met voorbeelddata.

Gebruik (vanuit de repo):
    swift run HomeFinance --snapshot <shots>          # schermen + telefoon.html met voorbeelddata
    python3 docs/video/bouw-video.py <shots> <werkmap>

Nodig: de premium neurale stem Pieter (via `tools/spreek.swift`, met de `swift`-interpreter), ffmpeg en Google Chrome (headless, voor kaarten en ondertitels).
Schrijft docs/video/homefinance-uitleg.mp4, .srt en script.md.
"""
import html, json, re, subprocess, sys
from pathlib import Path

SHOTS = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
HERE = Path(__file__).resolve().parent
CARDS = HERE / "kaarten"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H, FPS, XF = 1920, 1200, 30, 0.5     # uitvoer, beelden per seconde, duur overgang
PAD_IN, PAD_OUT = 0.4, 1.0              # stilte voor en na de stem per scène

# Stem: Pieter (premium, neuraal: com.apple.ttsbundle.gryphon-neural_Pieter_nl-NL_premium). `say` kent hem niet en valt
# dan stil terug op een andere stem; daarom via AVSpeechSynthesizer in tools/spreek.swift. Normaal tempo.
VOICE = "Pieter"
SPEAKER = HERE / "tools" / "spreek.swift"
# Uitspraak: alleen voor de stem, niet in de ondertitels. Voor Pieter (nog) geen aanpassingen;
# voor Xander was dit [("HomeFinance", "Hoom-fainens"), ("tags", "teks"), ("Mac", "Mek")].
SPEAK = []

# (scènetitel, beeld, zoom van, zoom tot, focus x, focus y, tekst)
SCENES = [
    ("HomeFinance", "kaart:titel", 1.00, 1.04, .3, .5,
     "HomeFinance. Je gezinsbegroting, in één oogopslag."),
    ("Dashboard", "dashboard.png", 1.10, 1.35, .2, .3,
     "Zie meteen wat je deze maand nog kunt uitgeven. Tot op de cent, met de rekensom erbij."),
    ("Aandacht", "dashboard.png", 1.20, 1.30, .95, .3,
     "Aandacht zet klaar wat er nog moet gebeuren. Vaste lasten, extra uitgaven en je saldo: alles op één scherm."),
    ("Importeren en nakijken", "review.png", 1.00, 1.20, .85, .45,
     "Importeer het bestand van je bank, en de app doet de voorstellen. De zekere boek je in één keer. "
     "Voortaan zo indelen? Eén vinkje."),
    ("Potjes", "pots.png", 1.00, 1.20, .3, .1,
     "Je spaargeld krijgt een bestemming, in potjes. Zie direct of je spaardoelen op koers liggen, en wat er "
     "straks in elk potje zit."),
    ("Automatisch sparen", "distributions.png", 1.00, 1.15, .5, .2,
     "Automatisch sparen verdeelt je vaste overboeking elke maand over de potjes. Vanzelf."),
    ("Te doen", "settleUp.png", 1.10, 1.30, .2, .1,
     "Te doen onthoudt wat er nog overgeboekt moet worden."),
    ("Tags", "tags.png", 1.05, 1.30, .25, .1,
     "Met tags volg je uitgaven zoals tanken, en zie je precies wat je nog terugkrijgt."),
    ("Maandgrid", "grid.png", 1.00, 1.12, .2, .2,
     "Het maandgrid toont je hele jaar, post voor post. Wat klopt, wat te laat is, en wat er nog komt."),
    ("Op de telefoon", "kaart:telefoon-kader", 1.00, 1.08, .35, .4,
     "En op de telefoon kijkt het hele gezin mee: wat er nog te besteden is, en wat er in de potjes van de "
     "kinderen zit."),
    ("HomeFinance", "kaart:eind", 1.00, 1.04, .3, .5,
     "HomeFinance: overzicht over je geld, op je eigen Mac."),
]


def run(*cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def chrome_png(src: Path, out: Path, transparent=False):
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
            "--force-device-scale-factor=1", f"--window-size={W},{H}", "--virtual-time-budget=1500",
            f"--screenshot={out}"]
    if transparent:
        args.append("--default-background-color=00000000")
    run(*args, src.as_uri(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def chunks(text: str):
    """Ondertitelregels: per zin, lange zinnen geknipt bij een komma of dubbele punt."""
    out = []
    for s in re.split(r"(?<=[.?!])\s+", text.strip()):
        while len(s) > 95:
            cut = max((m.end() for m in re.finditer(r"[,:]\s", s) if m.end() <= 95), default=0)
            if cut == 0:
                cut = s.rfind(" ", 0, 95) + 1
            out.append(s[:cut].strip())
            s = s[cut:].strip()
        out.append(s)
    return out


def subtitle_png(title: str, line: str, out: Path):
    page = WORK / "sub.html"
    page.write_text(f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;background:transparent;font-family:-apple-system,Helvetica,sans-serif}}
.b{{position:absolute;left:50%;bottom:56px;transform:translateX(-50%);max-width:1500px;background:rgba(20,28,24,.82);
color:#fff;border-radius:18px;padding:18px 34px 22px;text-align:center}}
.t{{font-size:24px;font-weight:600;color:#9fd3b8;letter-spacing:.5px;margin-bottom:6px}}
.l{{font-size:40px;line-height:1.3}}</style></head><body><div class="b"><div class="t">{html.escape(title)}</div>
<div class="l">{html.escape(line)}</div></div></body></html>""", encoding="utf-8")
    chrome_png(page, out, transparent=True)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    segments, srt, script = [], [], []
    start = 0.0
    for i, (title, image, z0, z1, fx, fy, text) in enumerate(SCENES):
        # Beeld
        if image.startswith("kaart:"):
            # Kaarten worden in de werkmap gerenderd, naast de stijl en de telefoonpagina met voorbeelddata.
            for f in [*CARDS.iterdir(), SHOTS / "telefoon.html"]:
                (WORK / f.name).write_bytes(f.read_bytes())
            img = WORK / f"{image[6:]}.png"
            chrome_png(WORK / f"{image[6:]}.html", img)
        else:
            img = SHOTS / image
        # Stem
        spoken = text
        for a, b in SPEAK:
            spoken = spoken.replace(a, b)
        aiff, wav = WORK / f"s{i:02}.caf", WORK / f"s{i:02}.wav"
        said = subprocess.run(["swift", str(SPEAKER), VOICE, spoken, str(aiff)], capture_output=True, text=True)
        if not said.stdout.startswith("klaar"):
            sys.exit(f"stem {VOICE} niet beschikbaar: {said.stdout}{said.stderr}")
        run("ffmpeg", "-y", "-v", "error", "-i", str(aiff), "-af",
            f"adelay={int(PAD_IN * 1000)}:all=1,apad=pad_dur={PAD_OUT},aresample=48000", "-ac", "2", str(wav))
        voice = duration(aiff)
        dur = PAD_IN + voice + PAD_OUT
        # Ondertitels: tijd per regel naar verhouding van het aantal tekens
        lines = chunks(text)
        total = sum(len(l) for l in lines)
        t, overlays = PAD_IN, []
        for j, line in enumerate(lines):
            d = voice * len(line) / total
            png = WORK / f"sub{i:02}_{j}.png"
            subtitle_png(title, line, png)
            overlays.append((png, t, t + d))
            srt.append((start + t, start + t + d, f"[{title}] {line}" if j == 0 else line))
            t += d
        # Segment: Ken Burns + ondertitels
        frames = int(round(dur * FPS))
        z = f"{z0}+({z1}-{z0})*on/{frames}"
        vf = [f"[0:v]scale={W * 2}:{H * 2}:flags=lanczos,setsar=1,"
              f"zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={frames}:s={W}x{H}:fps={FPS}[v0]"]
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(img)]
        for k, (png, a, b) in enumerate(overlays):
            inputs += ["-i", str(png)]
            vf.append(f"[v{k}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
        seg = WORK / f"seg{i:02}.mp4"
        run("ffmpeg", "-y", "-v", "error", *inputs, "-i", str(wav), "-filter_complex", ";".join(vf),
            "-map", f"[v{len(overlays)}]", "-map", f"{len(overlays) + 1}:a", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", str(seg))
        segments.append((seg, dur))
        script.append((title, image, text, dur))
        start += dur - XF
        print(f"scène {i}: {dur:.1f} s  {title}")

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
        "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", str(final))

    (HERE / "homefinance-uitleg.srt").write_text(
        "\n".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{l}\n" for n, (a, b, l) in enumerate(srt, 1)),
        encoding="utf-8")
    md = ["# Video HomeFinance: script", "",
          "Kort reclamefilmpje met de features van de app. Vertelstem: de premium neurale stem Pieter (`com.apple.ttsbundle.gryphon-neural_Pieter_nl-NL_premium`), normaal tempo, per scène aangeroepen met `swift docs/video/tools/spreek.swift Pieter \"<tekst>\" <uitvoer>.caf` (de `swift`-interpreter; `say` kent deze stem niet). Alle beelden zijn voorbeelddata (het verzonnen gezin Ouder 1, Ouder 2, Kind 1, Kind 2).",
          "", "Opnieuw bouwen: zie de kop van `bouw-video.py`.", ""]
    words = 0
    for title, image, text, dur in script:
        words += len(text.split())
        beeld = f"kaart `{image[6:]}`" if image.startswith("kaart:") else f"scherm `{image}`"
        md += [f"## {title}", "", f"*Beeld: {beeld} · {dur:.0f} s*", "", text, ""]
    md.insert(4, f"Totaal {words} woorden.")
    md.insert(5, "")
    (HERE / "script.md").write_text("\n".join(md), encoding="utf-8")
    print(f"klaar: {final}  ({duration(final):.1f} s, {words} woorden)")


if __name__ == "__main__":
    main()
