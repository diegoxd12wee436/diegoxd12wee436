# 🎨 Este programa crea tu tarjeta languages.svg con tus lenguajes REALES.
# GitHub lo ejecuta solo cada día (ver update-languages.yml).

import json
import os
import urllib.request

# ✏️ 1) DATOS QUE PUEDES CAMBIAR
USUARIO = "diegoxd12wee436"
EXTRAS = ["RobertoJarquinRR/AgroEco"]          # repos de otras cuentas que también cuentan
PRINCIPALES = ["C#", "JavaScript", "CSS", "HTML"]  # solo estos salen en la tarjeta
COLORES = {                                     # (color claro, color oscuro) de cada barra
    "C#": ("#c4a1ff", "#7c3aed"),
    "JavaScript": ("#ffe45c", "#f59e0b"),
    "CSS": ("#79c0ff", "#2563eb"),
    "HTML": ("#ffb38a", "#ef4444"),
}
FUENTE = "Segoe UI, Ubuntu, Arial, sans-serif"


# 🌐 2) PEDIRLE DATOS A GITHUB
def pedir(url):
    headers = {"User-Agent": "tarjeta-lenguajes", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
        return json.load(r)


def contar_lenguajes():
    repos = [r["full_name"] for r in pedir(f"https://api.github.com/users/{USUARIO}/repos?per_page=100")
             if not r["fork"]]          # ignoramos forks (copias de otros)
    repos += EXTRAS
    total = {}
    for repo in repos:
        for lenguaje, bytes_ in pedir(f"https://api.github.com/repos/{repo}/languages").items():
            total[lenguaje] = total.get(lenguaje, 0) + bytes_
    return total


# 🧮 3) CALCULAR PORCENTAJES (solo entre tus lenguajes principales)
def calcular(total):
    suma = sum(total.get(l, 0) for l in PRINCIPALES)
    datos = [(l, total.get(l, 0) / suma * 100) for l in PRINCIPALES]
    return sorted(datos, key=lambda x: -x[1])   # el más usado primero


# 🖌️ 4) DIBUJAR LA TARJETA
def dibujar(datos):
    W, H, TX, TW = 540, 300, 150, 290
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Lenguajes que más uso">', "<defs>",
         '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1b1f3a"/></linearGradient>',
         '<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="#c4a1ff"/><stop offset="0.5" stop-color="#79c0ff"/><stop offset="1" stop-color="#ffb38a"/></linearGradient>']
    for i, (nombre, _) in enumerate(datos):
        a, b = COLORES[nombre]
        s.append(f'<linearGradient id="g{i}" x1="0" x2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    s.append("</defs>")
    s.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="url(#bg)" stroke="#30363d" stroke-width="2"/>')
    s.append('<circle cx="472" cy="38" r="6" fill="#ff5f56"/><circle cx="492" cy="38" r="6" fill="#ffbd2e"/><circle cx="512" cy="38" r="6" fill="#27c93f"/>')
    s.append(f'<text x="30" y="46" font-family="{FUENTE}" font-size="22" font-weight="700" fill="#ffffff">Lenguajes que más uso</text>')
    s.append('<rect x="30" y="58" width="120" height="4" rx="2" fill="url(#ln)"/>')
    for i, (nombre, pct) in enumerate(datos):
        y = 118 + i * 52
        ancho = round(pct / 100 * TW, 1)
        claro = COLORES[nombre][0]
        s.append(f'<text x="30" y="{y+5}" font-family="{FUENTE}" font-size="16" font-weight="600" fill="#e6edf3">{nombre}</text>')
        s.append(f'<rect x="{TX}" y="{y-9}" width="{TW}" height="16" rx="8" fill="#21262d"/>')
        s.append(f'<rect x="{TX}" y="{y-9}" width="{ancho}" height="16" rx="8" fill="url(#g{i})"><animate attributeName="width" from="0" to="{ancho}" dur="1.1s" begin="{i*0.15:.2f}s" fill="freeze"/></rect>')
        s.append(f'<text x="{TX+TW+16}" y="{y+5}" font-family="{FUENTE}" font-size="15" font-weight="700" fill="{claro}">{pct:.1f}%</text>')
    s.append("</svg>")
    return "\n".join(s)


# ▶️ 5) EJECUTAR TODO
if __name__ == "__main__":
    datos = calcular(contar_lenguajes())
    with open("languages.svg", "w", encoding="utf-8") as f:
        f.write(dibujar(datos))
    for nombre, pct in datos:
        print(f"{nombre}: {pct:.1f}%")
