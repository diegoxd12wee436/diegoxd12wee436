# 🎨 Este programa crea tu tarjeta languages.svg con tus lenguajes REALES.
# Descubre solo qué lenguajes usas (con la API de GitHub), sin una lista fija.
# GitHub lo ejecuta solo cada día (ver update-languages.yml).

import html
import json
import os
import urllib.request

# ✏️ 1) DATOS QUE PUEDES CAMBIAR
USUARIO = "diegoxd12wee436"
EXTRAS = ["RobertoJarquinRR/AgroEco"]   # repos de otras cuentas que también cuentan
MAXIMO = 4                              # cuántos lenguajes salen como máximo
MINIMO = 2.0                            # un lenguaje con menos de este % no sale
MIN_PROYECTOS = 1                       # en cuántos proyectos debe estar (1 = sale aunque sea en uno solo)
MIN_BYTES = 1000                        # y con algo de código de verdad en cada uno
EXCLUIDOS = {                           # lo que NO es un lenguaje de programación
    "HTML", "CSS", "SCSS", "PHP","Sass", "Less", "Stylus", "Markdown", "XML", "XSLT",
    "JSON", "YAML", "TOML", "TeX", "Dockerfile", "Makefile", "Batchfile",
    "Jupyter Notebook", "SVG", "Text", "reStructuredText", "Gherkin",
    "Blade", "Twig", "Liquid", "Handlebars", "EJS", "Pug", "Smarty", "HTML+Razor",   # plantillas
}
COLOR_RESPALDO = "#8b949e"              # gris, si un lenguaje no tiene color conocido
COLORES = {"C#": "#178600"}             # 💚 colores que quieres fijar tú
FUENTE = "-apple-system, Segoe UI, Helvetica, Arial, sans-serif"


# 🌐 2) PEDIRLE DATOS A GITHUB
def pedir(url):
    headers = {"User-Agent": "tarjeta-lenguajes", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def contar_lenguajes():
    repos = [r["full_name"] for r in pedir(f"https://api.github.com/users/{USUARIO}/repos?per_page=100")
             if not r["fork"]]          # ignoramos forks (copias de otros)
    repos += EXTRAS
    return resumir([pedir(f"https://api.github.com/repos/{repo}/languages") for repo in repos])


def resumir(lista_de_repos):
    # recibe los lenguajes de cada repo y devuelve:
    #   total     -> cuántos bytes de código tienes de cada lenguaje
    #   proyectos -> en cuántos proyectos distintos usas cada lenguaje
    total, proyectos = {}, {}
    for lenguajes in lista_de_repos:
        for lenguaje, bytes_ in lenguajes.items():
            total[lenguaje] = total.get(lenguaje, 0) + bytes_
            if bytes_ >= MIN_BYTES:                       # que sea un uso de verdad, no 2 líneas
                proyectos[lenguaje] = proyectos.get(lenguaje, 0) + 1
    return total, proyectos


def cargar_colores():
    # los colores oficiales que GitHub usa para cada lenguaje (si falla, no pasa nada)
    try:
        url = "https://raw.githubusercontent.com/ozh/github-colors/master/colors.json"
        for nombre, info in pedir(url).items():
            if info.get("color"):
                COLORES.setdefault(nombre, info["color"])
    except Exception as e:
        print("No pude bajar los colores, uso gris:", e)


# 🧮 3) ELEGIR LOS LENGUAJES Y CALCULAR PORCENTAJES
def calcular(total, proyectos):
    # 1. quitamos lo que no es programación y lo que usas en muy pocos proyectos
    codigo = {l: b for l, b in total.items()
              if l not in EXCLUIDOS and proyectos.get(l, 0) >= MIN_PROYECTOS}
    suma = sum(codigo.values())
    if suma == 0:
        return []
    # 2. ordenamos del más usado al menos usado
    datos = sorted(((l, b / suma * 100) for l, b in codigo.items()), key=lambda x: -x[1])
    # 3. nos quedamos con los que pasan el mínimo, hasta el máximo
    datos = [d for d in datos if d[1] >= MINIMO][:MAXIMO]
    if not datos:
        return []
    # 4. repartimos el 100% entre los que quedaron
    nuevo_total = sum(p for _, p in datos)
    return [(l, p / nuevo_total * 100) for l, p in datos]


# 🖌️ 4) DIBUJAR LA TARJETA (estilo GitHub: plana, sobria, se adapta a modo claro y oscuro)
def dibujar(datos):
    W, H = 480, 104
    X0, BW, GAP = 24, 432, 2       # inicio de la barra, ancho total y espacio entre colores
    color = lambda n: COLORES.get(n, COLOR_RESPALDO)
    resumen = html.escape(", ".join(f"{n} {p:.1f}%" for n, p in datos))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FUENTE}" role="img" aria-label="Lenguajes: {resumen}">',
         f"<title>Lenguajes: {resumen}</title>",
         "<style>",
         ".lg-bg{fill:#ffffff;stroke:#d0d7de}.lg-t1{fill:#1f2328}.lg-t2{fill:#656d76}.lg-dot{fill:#1f2328;opacity:.09}",
         "@media (prefers-color-scheme: dark){.lg-bg{fill:#0d1117;stroke:#30363d}.lg-t1{fill:#e6edf3}.lg-t2{fill:#8b949e}.lg-dot{fill:#e6edf3;opacity:.07}}",
         ".lg-seg{transform-box:fill-box;transform-origin:left center;animation:lg-grow .8s cubic-bezier(.2,.8,.2,1) both}",
         ".lg-item{animation:lg-in .6s ease both}",
         "@keyframes lg-grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}",
         "@keyframes lg-in{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}",
         ".lg-grid{animation:lg-mover 10s linear infinite}",
         "@keyframes lg-mover{to{transform:translate(16px,16px)}}",
         ".lg-respira{opacity:0;animation:lg-pulso 3.6s ease-in-out 1.4s infinite}",
         "@keyframes lg-pulso{0%,100%{opacity:0}50%{opacity:.6}}",
         "@media (prefers-reduced-motion: reduce){.lg-seg,.lg-item,.lg-grid,.lg-respira{animation:none}}",
         "</style>",
         f'<clipPath id="lg-barra"><rect x="{X0}" y="46" width="{BW}" height="10" rx="5"/></clipPath>',
         f'<clipPath id="lg-tarjeta"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8"/></clipPath>',
         '<pattern id="lg-puntos" width="16" height="16" patternUnits="userSpaceOnUse"><circle class="lg-dot" cx="2" cy="2" r="1"/></pattern>',
         '<filter id="lg-brillo" x="-10%" y="-400%" width="120%" height="900%"><feGaussianBlur stdDeviation="5"/></filter>',
         f'<rect class="lg-bg" x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8" stroke-width="1"/>',
         f'<g clip-path="url(#lg-tarjeta)"><rect class="lg-grid" x="-16" y="-16" width="{W+32}" height="{H+32}" fill="url(#lg-puntos)"/></g>',
         f'<text class="lg-t1" x="{X0}" y="31" font-size="16" font-weight="600">Lenguajes</text>']

    # la barra: cada lenguaje es un pedazo de su color
    util = BW - GAP * (len(datos) - 1)
    # 💚 el brillo que "respira" detrás del lenguaje #1
    s.append(f'<rect class="lg-respira" x="{X0}" y="46" width="{datos[0][1] / 100 * util:.1f}" height="10" rx="5" fill="{color(datos[0][0])}" filter="url(#lg-brillo)"/>')
    s.append('<g clip-path="url(#lg-barra)">')
    x = X0
    for i, (nombre, pct) in enumerate(datos):
        ancho = pct / 100 * util
        s.append(f'<rect class="lg-seg" style="animation-delay:{i*0.2:.2f}s" x="{x:.1f}" y="46" width="{ancho:.1f}" height="10" fill="{color(nombre)}"/>')
        x += ancho + GAP
    s.append("</g>")

    # la leyenda: puntito + nombre + porcentaje
    anchos = [18 + len(n) * 7.4 + 6 + len(f"{p:.1f}%") * 6.9 for n, p in datos]
    espacio = max(14, min(28, (BW - sum(anchos)) / max(1, len(datos) - 1)))
    lx = X0
    for i, ((nombre, pct), ancho) in enumerate(zip(datos, anchos)):
        s.append(f'<g class="lg-item" style="animation-delay:{0.4 + i*0.15:.2f}s">')
        s.append(f'<circle cx="{lx+5:.1f}" cy="84" r="5" fill="{color(nombre)}"/>')
        s.append(f'<text class="lg-t1" x="{lx+18:.1f}" y="89" font-size="13" font-weight="600">{html.escape(nombre)}<tspan class="lg-t2" font-weight="400" dx="6">{pct:.1f}%</tspan></text>')
        s.append("</g>")
        lx += ancho + espacio
    s.append("</svg>")
    return "\n".join(s)


# ▶️ 5) EJECUTAR TODO
if __name__ == "__main__":
    cargar_colores()
    total, proyectos = contar_lenguajes()
    datos = calcular(total, proyectos)
    if not datos:
        raise SystemExit("No encontré lenguajes de programación, no cambio la tarjeta.")
    with open("languages.svg", "w", encoding="utf-8") as f:
        f.write(dibujar(datos))
    for nombre, pct in datos:
        print(f"{nombre}: {pct:.1f}%")
