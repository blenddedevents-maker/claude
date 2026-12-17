"""Genera subtitulos karaoke (.ass) a partir de subtitulos.txt + tiempos de whisper.

Estilo calcado del ejemplo: Montserrat ExtraBold, mayusculas, centrado, sombra suave.
Cada palabra empieza en blanco y se tine de rojo cuando se pronuncia (y se queda roja).
Uso: python3 generar_ass.py salida.ass
"""
import json, re, sys
from pathlib import Path

AQUI = Path(__file__).parent
FONT_SIZE = 42          # calibrado contra el ejemplo (ancho de texto equivalente)
MARGIN_V = 392          # base del texto a ~y=888 de 1280, como el ejemplo
ROJO = "&H00352AD4&"    # #D42A35 en BGR: rojo vivo, un punto apagado
BLANCO = "&H00FFFFFF&"
SOMBRA = "&H66000000&"  # negra, ~60 % opaca

words = [w for s in json.loads((AQUI / "transcripcion-whisper.json").read_text()) for w in s["words"]]
# junta tokens partidos tipo "l" + "'Arxiu"
merged = []
for w in words:
    t = w["w"].strip()
    if merged and (t.startswith("'") or t.startswith("-")):
        merged[-1]["e"] = w["e"]
    else:
        merged.append({"s": w["s"], "e": w["e"]})


def ts(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


lines = []
for raw in (AQUI / "subtitulos.txt").read_text().splitlines():
    if not raw.strip() or raw.startswith("#"):
        continue
    t0, t1, text = re.match(r"\s*([\d.]+)\s+([\d.]+)\s+(.*)", raw).groups()
    lines.append((float(t0), float(t1), text.strip()))

events = []
for t0, t1, text in lines:
    toks = text.upper().split()
    ww = [w for w in merged if t0 - 0.05 <= (w["s"] + w["e"]) / 2 <= t1 + 0.05]
    if len(ww) == len(toks):
        starts = [max(w["s"], t0) for w in ww]
    else:  # reparto proporcional por letras si no cuadra el numero de palabras
        sp_end = min(t1, ww[-1]["e"]) if ww else t1
        sp0 = max(t0, ww[0]["s"]) if ww else t0
        n = [len(t) for t in toks]
        acc, starts = 0, []
        for k in n:
            starts.append(sp0 + (sp_end - sp0) * acc / sum(n))
            acc += k
    # \k: la palabra pasa de SecondaryColour (blanco) a PrimaryColour (rojo) al llegar su tiempo
    parts, prev = [], t0
    for tok, st in zip(toks, starts):
        lead = max(0, round((st - prev) * 100))
        parts.append(f"{{\\k{lead}}}{tok}")
        prev = prev + lead / 100
    body = " ".join(parts)
    events.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Karaoke,,0,0,0,,{body}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Montserrat ExtraBold,{FONT_SIZE},{ROJO},{BLANCO},{SOMBRA},{SOMBRA},0,0,0,0,100,100,0,0,1,0.6,2.5,2,30,30,{MARGIN_V},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n"
Path(sys.argv[1]).write_text(ass)
print(f"{len(events)} subtitulos -> {sys.argv[1]}")
