# 🎨 Este programa crea tu tarjeta languages.svg con tus lenguajes REALES.
# GitHub lo ejecuta solo cada día (ver update-languages.yml).

import json
import os
import urllib.request

# ✏️ 1) DATOS QUE PUEDES CAMBIAR
USUARIO = "diegoxd12wee436"
EXTRAS = ["RobertoJarquinRR/AgroEco"]          # repos de otras cuentas que también cuentan
PRINCIPALES = ["C#", "JavaScript", "CSS", "HTML"]  # solo estos salen en la tarjeta
COLORES = {                                     # colores oficiales de GitHub para cada lenguaje
    "C#": "#178600",          # 💚 verde
    "JavaScript": "#f1e05a",
    "CSS": "#663399",
    "HTML": "#e34c26",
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


# 🖌️ 4) DIBUJAR LA TARJETA (estilo GitHub: plana, sobria, se adapta a modo claro y oscuro)
def dibujar(datos):
    W, H = 480, 104
    X0, BW, GAP = 24, 432, 2       # inicio de la barra, ancho total y espacio entre colores
    resumen = ", ".join(f"{n} {p:.1f}%" for n, p in datos)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FUENTE}" role="img" aria-label="Lenguajes: {resumen}">',
         f"<title>Lenguajes: {resumen}</title>",
         "<style>",
         ".lg-bg{fill:#ffffff;stroke:#d0d7de}.lg-t1{fill:#1f2328}.lg-t2{fill:#656d76}",
         "@media (prefers-color-scheme: dark){.lg-bg{fill:#0d1117;stroke:#30363d}.lg-t1{fill:#e6edf3}.lg-t2{fill:#8b949e}}",
         "</style>",
         f'<clipPath id="lg-barra"><rect x="{X0}" y="46" width="{BW}" height="10" rx="5"/></clipPath>',
         f'<rect class="lg-bg" x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8" stroke-width="1"/>',
         f'<text class="lg-t1" x="{X0}" y="31" font-size="16" font-weight="600">Lenguajes</text>']

    # la barra: cada lenguaje es un pedazo de su color
    util = BW - GAP * (len(datos) - 1)
    s.append('<g clip-path="url(#lg-barra)">')
    x = X0
    for nombre, pct in datos:
        ancho = pct / 100 * util
        s.append(f'<rect x="{x:.1f}" y="46" width="{ancho:.1f}" height="10" fill="{COLORES[nombre]}"/>')
        x += ancho + GAP
    s.append("</g>")

    # la leyenda: puntito + nombre + porcentaje, repartidos en una línea
    anchos = [18 + len(n) * 7.4 + 6 + len(f"{p:.1f}%") * 6.9 for n, p in datos]
    espacio = max(14, (BW - sum(anchos)) / (len(datos) - 1))
    lx = X0
    for (nombre, pct), ancho in zip(datos, anchos):
        s.append(f'<circle cx="{lx+5:.1f}" cy="84" r="5" fill="{COLORES[nombre]}"/>')
        s.append(f'<text class="lg-t1" x="{lx+18:.1f}" y="89" font-size="13" font-weight="600">{nombre}<tspan class="lg-t2" font-weight="400" dx="6">{pct:.1f}%</tspan></text>')
        lx += ancho + espacio
    s.append("</svg>")
    return "\n".join(s)


# ▶️ 5) EJECUTAR TODO
if __name__ == "__main__":
    datos = calcular(contar_lenguajes())
    with open("languages.svg", "w", encoding="utf-8") as f:
        f.write(dibujar(datos))
    for nombre, pct in datos:
        print(f"{nombre}: {pct:.1f}%")
