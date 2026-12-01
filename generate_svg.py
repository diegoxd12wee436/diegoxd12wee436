# 🎨 Este programa crea tu tarjeta languages.svg con tus lenguajes REALES.
# GitHub lo ejecuta solo cada día (ver update-languages.yml).

import json
import os
import urllib.request

# ✏️ 1) DATOS QUE PUEDES CAMBIAR
USUARIO = "diegoxd12wee436"
EXTRAS = ["RobertoJarquinRR/AgroEco"]          # repos de otras cuentas que también cuentan
PRINCIPALES = ["C#", "JavaScript", "CSS", "HTML"]  # solo estos salen en la tarjeta
COLORES = {                                     # (color claro, color oscuro) de cada lenguaje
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


# 🖌️ 4) DIBUJAR LA TARJETA (una sola barra con todos los colores)
def dibujar(datos):
    W, H = 600, 140
    X0, BW = 30, 540          # donde empieza la barra y qué tan ancha es
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Lenguajes">', "<defs>",
         '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1b1f3a"/></linearGradient>',
         f'<clipPath id="redonda"><rect x="{X0}" y="62" width="{BW}" height="16" rx="8"/></clipPath>',
         f'<clipPath id="revela"><rect x="{X0}" y="62" width="0" height="16"><animate attributeName="width" from="0" to="{BW}" dur="1.2s" fill="freeze"/></rect></clipPath>']
    for i, (nombre, _) in enumerate(datos):
        a, b = COLORES[nombre]
        s.append(f'<linearGradient id="g{i}" x1="0" x2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    s.append("</defs>")
    s.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="url(#bg)" stroke="#30363d" stroke-width="2"/>')
    s.append('<circle cx="524" cy="32" r="5" fill="#ff5f56"/><circle cx="542" cy="32" r="5" fill="#ffbd2e"/><circle cx="560" cy="32" r="5" fill="#27c93f"/>')
    s.append(f'<text x="30" y="40" font-family="{FUENTE}" font-size="22" font-weight="700" fill="#ffffff">Lenguajes</text>')

    # la barra: cada lenguaje es un pedazo del color que le toca
    s.append('<g clip-path="url(#redonda)"><g clip-path="url(#revela)">')
    s.append(f'<rect x="{X0}" y="62" width="{BW}" height="16" fill="#21262d"/>')
    x = X0
    for i, (nombre, pct) in enumerate(datos):
        ancho = pct / 100 * BW
        s.append(f'<rect x="{x:.1f}" y="62" width="{ancho:.1f}" height="16" fill="url(#g{i})" stroke="#0f1226" stroke-width="2"/>')
        x += ancho
    s.append("</g></g>")

    # la leyenda: puntito de color + nombre + porcentaje
    for i, (nombre, pct) in enumerate(datos):
        lx = X0 + i * 135
        a, b = COLORES[nombre]
        s.append(f'<circle cx="{lx+6}" cy="103" r="6" fill="url(#g{i})"/>')
        s.append(f'<text x="{lx+18}" y="108" font-family="{FUENTE}" font-size="15" font-weight="600" fill="#e6edf3">{nombre}</text>')
        s.append(f'<text x="{lx+18}" y="128" font-family="{FUENTE}" font-size="17" font-weight="700" fill="{a}">{pct:.1f}%</text>')
    s.append("</svg>")
    return "\n".join(s)


# ▶️ 5) EJECUTAR TODO
if __name__ == "__main__":
    datos = calcular(contar_lenguajes())
    with open("languages.svg", "w", encoding="utf-8") as f:
        f.write(dibujar(datos))
    for nombre, pct in datos:
        print(f"{nombre}: {pct:.1f}%")
