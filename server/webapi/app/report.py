"""PDF «Акт фитосанитарного обследования» (формальный бланк)."""
from __future__ import annotations

import io
import math
from datetime import datetime, timezone
from typing import Any

import requests
from PIL import Image, ImageDraw
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

WORKSPACE = "povilika"
MAP_W, MAP_H = 1200, 720
PEST = "Cuscuta campestris (повилика полевая)"

_FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _register_fonts() -> tuple[str, str]:
    try:
        pdfmetrics.registerFont(TTFont("DejaVu", _FONT_REG))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", _FONT_BOLD))
        return "DejaVu", "DejaVu-Bold"
    except Exception:
        return "Helvetica", "Helvetica-Bold"


def _lonlat_to_mercator(lon: float, lat: float) -> tuple[float, float]:
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0)
    y = y * 20037508.34 / 180.0
    return x, y


def _feature_ring(geom: dict) -> list[tuple[float, float]]:
    if not geom:
        return []
    t = geom.get("type")
    coords = geom.get("coordinates") or []
    if t == "Polygon" and coords:
        return [(c[0], c[1]) for c in coords[0]]
    if t == "MultiPolygon" and coords:
        return [(c[0], c[1]) for c in coords[0][0]]
    return []


def _centroid(ring: list[tuple[float, float]]) -> tuple[float, float]:
    if len(ring) < 3:
        return (0.0, 0.0)
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def _bbox_mercator(rings: list[list[tuple[float, float]]], pad: float = 0.08) -> tuple[float, float, float, float]:
    xs, ys = [], []
    for ring in rings:
        for lon, lat in ring:
            x, y = _lonlat_to_mercator(lon, lat)
            xs.append(x)
            ys.append(y)
    if not xs:
        return (6000000, 5000000, 9000000, 7000000)
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    dx = max(maxx - minx, 50.0)
    dy = max(maxy - miny, 50.0)
    target = MAP_W / MAP_H
    if dx / dy < target:
        dx = dy * target
    else:
        dy = dx / target
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    dx *= 1 + pad
    dy *= 1 + pad
    return cx - dx / 2, cy - dy / 2, cx + dx / 2, cy + dy / 2


def fetch_foci(
    geoserver_url: str,
    *,
    survey_layer: str | None = None,
    fids: list[str] | None = None,
    timeout: int = 60,
) -> list[dict[str, Any]]:
    params: dict[str, str] = {
        "service": "WFS",
        "version": "1.1.0",
        "request": "GetFeature",
        "typeName": f"{WORKSPACE}:foci",
        "outputFormat": "application/json",
        "srsName": "EPSG:4326",
    }
    if fids:
        params["featureid"] = ",".join(fids)
    elif survey_layer:
        safe = survey_layer.replace("'", "''")
        params["CQL_FILTER"] = f"survey_layer = '{safe}'"

    r = requests.get(f"{geoserver_url.rstrip('/')}/{WORKSPACE}/wfs", params=params, timeout=timeout)
    r.raise_for_status()
    return list((r.json()).get("features") or [])


def fetch_map_png(
    geoserver_url: str,
    layer: str,
    bbox: tuple[float, float, float, float],
    width: int = MAP_W,
    height: int = MAP_H,
    timeout: int = 90,
) -> bytes | None:
    minx, miny, maxx, maxy = bbox
    params = {
        "service": "WMS",
        "version": "1.1.1",
        "request": "GetMap",
        "layers": f"{WORKSPACE}:{layer}",
        "styles": "",
        "srs": "EPSG:3857",
        "bbox": f"{minx},{miny},{maxx},{maxy}",
        "width": str(width),
        "height": str(height),
        "format": "image/png",
        "bgcolor": "0xFFFFFF",
        "transparent": "false",
    }
    r = requests.get(f"{geoserver_url.rstrip('/')}/{WORKSPACE}/wms", params=params, timeout=timeout)
    ctype = r.headers.get("content-type", "")
    if r.status_code == 200 and ctype.startswith("image/"):
        return r.content
    return None


def _overlay_polygons(
    png: bytes | None,
    rings: list[list[tuple[float, float]]],
    bbox: tuple[float, float, float, float],
) -> bytes:
    minx, miny, maxx, maxy = bbox
    if png:
        img = Image.open(io.BytesIO(png)).convert("RGBA")
    else:
        img = Image.new("RGBA", (MAP_W, MAP_H), (245, 245, 245, 255))
    draw = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    dx = maxx - minx or 1.0
    dy = maxy - miny or 1.0

    def to_px(lon: float, lat: float) -> tuple[float, float]:
        x, y = _lonlat_to_mercator(lon, lat)
        return (x - minx) / dx * w, (maxy - y) / dy * h

    for ring in rings:
        if len(ring) < 3:
            continue
        pts = [to_px(lon, lat) for lon, lat in ring]
        draw.polygon(pts, outline=(198, 40, 40, 255), fill=(198, 40, 40, 70))
        draw.line(pts + [pts[0]], fill=(198, 40, 40, 255), width=3)

    out = io.BytesIO()
    img.convert("RGB").save(out, format="PNG")
    return out.getvalue()


def build_act_pdf(
    *,
    geoserver_url: str,
    survey_layer: str,
    farm: str,
    field: str,
    survey_date: str,
    features: list[dict[str, Any]],
) -> bytes:
    font, font_bold = _register_fonts()
    rings = [_feature_ring(f.get("geometry") or {}) for f in features]
    rings = [r for r in rings if len(r) >= 3]
    bbox = _bbox_mercator(rings)
    base_png = fetch_map_png(geoserver_url, survey_layer, bbox) if survey_layer else None
    map_png = _overlay_polygons(base_png, rings, bbox)

    rows_data: list[tuple[int, float, float, float, float]] = []
    total_m2 = 0.0
    for i, f in enumerate(features, start=1):
        props = f.get("properties") or {}
        ring = _feature_ring(f.get("geometry") or {})
        lon, lat = _centroid(ring)
        area_ha = float(props.get("area_ha") or 0.0)
        area_m2 = area_ha * 10000.0
        total_m2 += area_m2
        rows_data.append((i, lon, lat, area_m2, area_ha))

    all_pts = [p for r in rings for p in r]
    if all_pts:
        field_lon = sum(p[0] for p in all_pts) / len(all_pts)
        field_lat = sum(p[1] for p in all_pts) / len(all_pts)
    else:
        field_lon = field_lat = 0.0

    today = datetime.now(timezone.utc).astimezone()
    act_no = f"ФСО-{abs(hash(survey_layer)) % 100000}-{today.strftime('%Y%m%d')}"

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title=f"Акт фитосанитарного обследования № {act_no}",
    )
    styles = getSampleStyleSheet()
    center = ParagraphStyle("C", parent=styles["Normal"], fontName=font_bold, fontSize=14, alignment=1, leading=18)
    body = ParagraphStyle("B", parent=styles["Normal"], fontName=font, fontSize=10, leading=14)
    h = ParagraphStyle("H", parent=styles["Normal"], fontName=font_bold, fontSize=11, leading=14, spaceBefore=8, spaceAfter=4)
    small = ParagraphStyle("S", parent=styles["Normal"], fontName=font, fontSize=8, textColor=colors.HexColor("#555555"), alignment=1)

    story: list[Any] = []
    story.append(Paragraph("АКТ<br/>фитосанитарного обследования", center))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"№ {act_no}", ParagraphStyle("N", parent=body, alignment=1)))
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            f"«{today.strftime('%d.%m.%Y')}» г.&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
            f"Хозяйство: <b>{farm}</b>, поле: <b>{field}</b>",
            body,
        )
    )
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "Настоящий акт составлен по результатам дистанционного фитосанитарного "
            f"обследования на наличие карантинного сорного растения {PEST} "
            "на основе ортофотоплана аэрофотосъёмки БПЛА.",
            body,
        )
    )
    story.append(Paragraph("1. Общие сведения", h))
    info = [
        ["Хозяйство (землепользователь)", farm],
        ["Поле / участок", field],
        ["Дата аэрофотосъёмки", survey_date or "—"],
        ["Дата составления акта", today.strftime("%d.%m.%Y")],
        ["Координаты центра участка (WGS-84)", f"{field_lat:.6f}° с.ш., {field_lon:.6f}° в.д."],
        ["Объект выявления", PEST],
        ["Количество выявленных очагов", str(len(features))],
    ]
    t_info = Table(info, colWidths=[75 * mm, 95 * mm])
    t_info.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("FONTNAME", (1, 0), (1, -1), font_bold),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(t_info)

    story.append(Paragraph("2. Схема расположения очагов на участке", h))
    story.append(RLImage(io.BytesIO(map_png), width=170 * mm, height=102 * mm))
    story.append(Paragraph("Рисунок. Ортофотоплан с контурами очагов повилики.", small))

    story.append(Paragraph("3. Сведения о выявленных очагах", h))
    table_data = [["№ п/п", "Долгота, °", "Широта, °", "Площадь, м²", "Площадь, га"]]
    for n, lon, lat, m2, ha in rows_data:
        table_data.append([str(n), f"{lon:.6f}", f"{lat:.6f}", f"{m2:.1f}", f"{ha:.4f}"])
    tbl = Table(table_data, colWidths=[15 * mm, 35 * mm, 35 * mm, 35 * mm, 30 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 0), font_bold),
                ("FONTNAME", (0, 1), (-1, -1), font),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEEEEE")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("ALIGN", (0, 1), (0, -1), "CENTER"),
                ("ALIGN", (-2, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(tbl)
    story.append(Spacer(1, 6))
    totals = [
        ["Итого очагов", str(len(features))],
        ["Общая площадь заражения, м²", f"{total_m2:.1f}"],
        ["Общая площадь заражения, га", f"{total_m2 / 10000:.4f}"],
    ]
    tt = Table(totals, colWidths=[120 * mm, 50 * mm])
    tt.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font_bold),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(tt)

    story.append(Paragraph("4. Заключение", h))
    story.append(
        Paragraph(
            f"На обследованном участке выявлено {len(features)} очаг(ов) повилики полевой "
            f"общей площадью {total_m2:.1f} м² ({total_m2 / 10000:.4f} га). "
            "Рекомендуется проведение мероприятий по локализации и ликвидации очагов "
            "в соответствии с действующими фитосанитарными требованиями.",
            body,
        )
    )
    story.append(Paragraph("5. Подписи", h))
    story.append(Spacer(1, 10))
    for role in (
        "Представитель организации",
        "Специалист (агроном / фитопатолог)",
        "Представитель хозяйства",
    ):
        story.append(Paragraph(f"{role}: ________________ / ________________", body))
        story.append(Paragraph("(подпись)&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(ФИО)", small))
        story.append(Spacer(1, 8))
    story.append(Paragraph("М.П.", body))
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "Акт составлен в двух экземплярах. Приложение: схема очагов (разд. 2), таблица очагов (разд. 3).",
            small,
        )
    )

    doc.build(story)
    return buf.getvalue()
