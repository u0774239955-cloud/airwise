"""Original SVG artwork and HTML snippets for the dashboard look. Pure Python (no Streamlit): unit-tested.

The skylines are simple silhouettes drawn for this project (canal houses, TV tower and gate, tower and mansard roofs).
Optional photos: put assets/photos/<city>.jpg (amsterdam, berlin, paris) and hero.jpg in the project; they replace
the drawings automatically. Photos must be your own or properly licensed, and credited in assets/photos/CREDITS.md.
"""
import base64
from pathlib import Path

from . import config as C

PHOTO_DIR = C.ROOT / "assets" / "photos"
NAVY, SKY1, SKY2 = "#0b2540", "#0f4c81", "#5aa9d6"
_WIN = 'fill="#ffffff" fill-opacity="0.22"'


def _amsterdam() -> str:
    hs = [62, 78, 56, 84, 66, 74, 58, 80, 64, 70]
    ws = [28, 30, 26, 32, 28, 30, 26, 32, 28, 30]
    x, out = 4, []
    for i, (h, w) in enumerate(zip(hs, ws)):
        y = 110 - h
        out.append(f'<rect x="{x}" y="{y}" width="{w - 1}" height="{h}"/>')
        k = i % 3
        if k == 0:     # spout gable
            out.append(f'<polygon points="{x},{y} {x + (w - 1) / 2},{y - 12} {x + w - 1},{y}"/>')
        elif k == 1:   # bell gable
            out.append(f'<path d="M{x} {y} Q{x + 4} {y - 10} {x + (w - 1) / 2} {y - 11} Q{x + w - 5} {y - 10} {x + w - 1} {y} Z"/>')
        else:          # stepped gable
            m = x + (w - 1) / 2
            out.append(f'<polygon points="{x},{y} {x},{y - 5} {m - 5},{y - 5} {m - 5},{y - 10} {m + 5},{y - 10} '
                       f'{m + 5},{y - 5} {x + w - 1},{y - 5} {x + w - 1},{y}"/>')
        for r in range(max(1, (h - 14) // 16)):
            for cx in (x + 5, x + w - 11):
                out.append(f'<rect x="{cx}" y="{y + 8 + r * 16}" width="6" height="9" {_WIN}/>')
        x += w
    return "".join(out)


def _berlin() -> str:
    o = ['<rect x="58" y="22" width="4" height="88"/><polygon points="52,110 58,70 62,70 68,110"/>',
         '<circle cx="60" cy="46" r="10"/><rect x="59.2" y="6" width="1.6" height="34"/>',
         '<rect x="126" y="98" width="104" height="12"/><rect x="122" y="50" width="112" height="9"/>',
         '<rect x="132" y="40" width="92" height="10"/><rect x="156" y="31" width="44" height="9"/>',
         '<rect x="170" y="22" width="16" height="9"/>']
    for i in range(6):
        o.append(f'<rect x="{130 + i * 18.4:.1f}" y="59" width="7" height="39"/>')
    for cx in (160, 170, 186, 196):
        o.append(f'<rect x="{cx}" y="25" width="5" height="6"/>')
    for x, h in [(246, 52), (262, 70), (278, 44)]:
        o.append(f'<rect x="{x}" y="{110 - h}" width="14" height="{h}"/>')
        o.append(f'<rect x="{x + 3}" y="{110 - h + 7}" width="3" height="5" {_WIN}/><rect x="{x + 8}" y="{110 - h + 7}" width="3" height="5" {_WIN}/>')
    return "".join(o)


def _paris() -> str:
    o = ['<path d="M36 110 C46 92 52 82 56 74 L56 70 L64 70 L64 74 C68 82 74 92 84 110 L76 110 C70 98 64 92 60 90 C56 92 50 98 44 110 Z"/>',
         '<rect x="54" y="68" width="12" height="3"/><polygon points="56,68 58,40 62,40 64,68"/>',
         '<rect x="56" y="38" width="8" height="3"/><polygon points="58,38 60,12 62,38"/><rect x="59.4" y="2" width="1.2" height="12"/>']
    x = 100
    for i, (w, h) in enumerate([(40, 50), (36, 58), (44, 48), (38, 54), (40, 46)]):
        y = 110 - h
        o.append(f'<rect x="{x}" y="{y}" width="{w - 2}" height="{h}"/>')
        o.append(f'<polygon points="{x - 2},{y} {x + 5},{y - 11} {x + w - 9},{y - 11} {x + w},{y}"/>')
        o.append(f'<rect x="{x + 8}" y="{y - 17}" width="3" height="7"/><rect x="{x + w - 16}" y="{y - 17}" width="3" height="7"/>')
        for r in range(2):
            for c in range(3):
                o.append(f'<rect x="{x + 5 + c * ((w - 14) / 2.4):.1f}" y="{y + 7 + r * 16}" width="5" height="9" {_WIN}/>')
        x += w
    return "".join(o)


_DRAW = {"Amsterdam": (_amsterdam, 300), "Berlin": (_berlin, 300), "Paris": (_paris, 300)}


def skyline_svg(city: str, fill: str = NAVY, opacity: float = 0.92, water: bool = True) -> str:
    """Standalone SVG of one city's skyline (viewBox 300 x 124)."""
    draw, w = _DRAW[city]
    wat = ""
    if water:
        wat = (f'<rect x="0" y="110" width="{w}" height="14" fill="{fill}" fill-opacity="0.35"/>'
               + "".join(f'<rect x="{x}" y="{114 + (x % 3) * 3}" width="22" height="1.4" fill="#fff" fill-opacity="0.25"/>'
                         for x in range(8, w, 38)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 124" preserveAspectRatio="xMidYMax meet" '
            f'role="img" aria-label="{city} skyline illustration"><g fill="{fill}" fill-opacity="{opacity}">{draw()}</g>{wat}</svg>')


def hero_skyline_svg() -> str:
    """Wide banner strip: the three skylines side by side, plus soft haze circles."""
    g = ""
    for i, city in enumerate(["Amsterdam", "Berlin", "Paris"]):
        draw, _ = _DRAW[city]
        g += f'<g transform="translate({i * 310 + 5},0)">{draw()}</g>'
    haze = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" fill-opacity="{o}"/>'
                   for cx, cy, r, o in [(120, 40, 46, .07), (330, 28, 60, .06), (560, 52, 40, .08), (760, 30, 54, .06), (880, 60, 30, .08)])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 935 124" preserveAspectRatio="xMidYMax slice" '
            f'role="img" aria-label="Skylines of Amsterdam, Berlin and Paris">{haze}'
            f'<g fill="{NAVY}" fill-opacity="0.94">{g}</g>'
            f'<rect x="0" y="110" width="935" height="14" fill="{NAVY}"/></svg>')


def photo_data_uri(name: str, photo_dir: Path = PHOTO_DIR) -> str | None:
    """data: URI of assets/photos/<name>.(jpg|jpeg|png|webp) if present, else None."""
    for ext, mime in [("jpg", "image/jpeg"), ("jpeg", "image/jpeg"), ("png", "image/png"), ("webp", "image/webp")]:
        p = Path(photo_dir) / f"{name.lower()}.{ext}"
        if p.exists():
            return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return None


def city_visual(city: str, photo_dir: Path = PHOTO_DIR) -> str:
    """HTML for a city card image: the user's photo if available, otherwise the drawn skyline."""
    uri = photo_data_uri(city, photo_dir)
    if uri:
        return f'<div class="aw-cityimg" style="background-image:url({uri})"></div>'
    return f'<div class="aw-cityimg aw-draw">{skyline_svg(city, fill="#ffffff", opacity=0.9)}</div>'


def hero_html(title: str, subtitle: str, tall: bool = True, photo_dir: Path = PHOTO_DIR) -> str:
    uri = photo_data_uri("hero", photo_dir)
    bg = f"linear-gradient(180deg,rgba(11,37,64,.55),rgba(11,37,64,.85)),url({uri}) center/cover" if uri else \
        f"linear-gradient(135deg,{SKY1} 0%,{SKY2} 100%)"
    cls = "aw-hero aw-tall" if tall else "aw-hero aw-short"
    art = "" if uri else f'<div class="aw-art">{hero_skyline_svg()}</div>'
    return (f'<div class="{cls}" style="background:{bg}">{art}'
            f'<div class="aw-herotext"><div class="aw-title">{title}</div><div class="aw-sub">{subtitle}</div></div></div>')


def city_card_html(city: str, rows: list[tuple[str, str]], photo_dir: Path = PHOTO_DIR) -> str:
    """rows: (label, value) lines shown under the image."""
    body = "".join(f'<div class="aw-row"><span>{a}</span><b>{b}</b></div>' for a, b in rows)
    return (f'<div class="aw-card" style="--accent:{C.CITY_COLORS[city]}">{city_visual(city, photo_dir)}'
            f'<div class="aw-cardbody"><div class="aw-city">{city}</div>{body}</div></div>')


CSS = f"""
<style>
.stApp {{ background: linear-gradient(180deg,#eaf1f8 0%,#f7f9fc 320px); }}
.block-container {{ padding-top: 1.2rem; max-width: 1280px; }}
h1,h2,h3 {{ color:{NAVY}; }}
.aw-hero {{ position:relative; overflow:hidden; border-radius:16px; color:#fff; margin-bottom:1.1rem;
           box-shadow:0 6px 20px rgba(11,37,64,.22); }}
.aw-tall {{ min-height:250px; }} .aw-short {{ min-height:104px; }}
.aw-art {{ position:absolute; left:0; right:0; bottom:0; height:48%; opacity:.95; }}
.aw-short .aw-art {{ height:92%; opacity:.22; }}
.aw-art svg {{ width:100%; height:100%; display:block; }}
.aw-herotext {{ position:relative; padding:1.3rem 1.6rem; max-width:1000px; }}
.aw-title {{ text-shadow:0 1px 3px rgba(0,0,0,.3); font-size:1.9rem; font-weight:750; letter-spacing:-.01em; line-height:1.15; }}
.aw-short .aw-title {{ font-size:1.6rem; }}
.aw-sub {{ margin-top:.35rem; font-size:1.02rem; opacity:.93; text-shadow:0 1px 2px rgba(0,0,0,.25); }}
.aw-card {{ background:#fff; border-radius:14px; overflow:hidden; box-shadow:0 3px 12px rgba(11,37,64,.12);
           border-top:4px solid var(--accent); height:100%; }}
.aw-cityimg {{ height:120px; background:linear-gradient(160deg,var(--accent),#0b2540); background-size:cover; background-position:center; }}
.aw-draw svg {{ width:100%; height:100%; display:block; }}
.aw-cardbody {{ padding:.7rem 1rem .9rem; }}
.aw-city {{ font-weight:750; font-size:1.15rem; color:{NAVY}; margin-bottom:.35rem; }}
.aw-row {{ display:flex; justify-content:space-between; font-size:.9rem; padding:.12rem 0; color:#44566a; }}
.aw-row b {{ color:{NAVY}; }}
div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] {{ background:#fff; border-radius:12px; padding:6px;
           box-shadow:0 2px 10px rgba(11,37,64,.08); }}
div[data-testid="stMetric"] {{ background:#fff; border:none; border-radius:12px; padding:10px 14px;
           box-shadow:0 2px 10px rgba(11,37,64,.08); }}
div[data-testid="stMetricValue"] {{ font-size:1.6rem; color:{NAVY}; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border-radius:12px; }}
.aw-foot {{ text-align:center; color:#6b7c90; font-size:.82rem; padding:1.4rem 0 .4rem; }}
</style>
"""
