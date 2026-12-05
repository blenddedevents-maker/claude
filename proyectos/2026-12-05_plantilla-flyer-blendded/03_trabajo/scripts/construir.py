"""Mete las fuentes en base64 dentro del HTML para que sea un solo archivo que funcione offline.
Uso: python3 construir.py plantilla.src.html salida.html"""
import base64, sys, pathlib
src, out = map(pathlib.Path, sys.argv[1:3])
fdir = src.parent / "fuentes"
faces = [("Gloock", "gloock-latin-400-normal", 400, "normal"),
         ("Bodoni Moda", "bodoni-moda-latin-500-italic", 500, "italic"),
         ("Bodoni Moda", "bodoni-moda-latin-700-italic", 700, "italic"),
         ("Inter Tight", "inter-tight-latin-500-normal", 500, "normal"),
         ("Inter Tight", "inter-tight-latin-700-normal", 700, "normal"),
         ("Inter Tight", "inter-tight-latin-800-normal", 800, "normal"),
         ("Anton", "anton-latin-400-normal", 400, "normal"),
         ("Permanent Marker", "permanent-marker-latin-400-normal", 400, "normal")]
css = "".join(
    f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};"
    f"src:url(data:font/woff2;base64,{base64.b64encode((fdir/(f+'.woff2')).read_bytes()).decode()}) format('woff2');}}\n"
    for fam, f, w, st in faces)
logo = "data:image/png;base64," + base64.b64encode((src.parent / "logo-blendded_1400.png").read_bytes()).decode()
out.write_text(src.read_text().replace("/*FUENTES*/", css).replace("__LOGO__", logo))
print("ok", out, out.stat().st_size // 1024, "KB")
