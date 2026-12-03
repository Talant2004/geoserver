#!/usr/bin/env python3
"""Capture real screenshots of povilika_gui (and detect_gui if deps present)."""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from PIL import Image
from Xlib import X, display

import povilika_cli as cli
import povilika_gui as gui

REAL = Path(__file__).resolve().parent / "screens" / "real"
REAL.mkdir(parents=True, exist_ok=True)


def grab_povilika(path: Path) -> None:
    d = display.Display()
    root = d.screen().root
    hits = []

    def walk(w):
        try:
            cls = w.get_wm_class() or ()
        except Exception:
            cls = ()
        if "Povilika" in cls or "povilika" in str(cls).lower():
            hits.append(w)
        try:
            for c in w.query_tree().children:
                walk(c)
        except Exception:
            pass

    walk(root)
    best = None
    best_a = 0
    for w in hits:
        g = w.get_geometry()
        a = g.width * g.height
        if a > best_a and g.width > 400:
            best, best_a = w, a
    if not best:
        raise RuntimeError(f"no Povilika window for {path.name}")
    g = best.get_geometry()
    raw = best.get_image(0, 0, g.width, g.height, X.ZPixmap, 0xFFFFFFFF)
    img = Image.frombytes("RGB", (g.width, g.height), raw.data, "raw", "BGRX")
    img.save(path)
    print("saved", path, img.size)


def main() -> None:
    app = gui.App()
    app.update_idletasks()
    app.update()
    time.sleep(0.8)
    grab_povilika(REAL / "e3_01_upload_tab.png")

    app.nb.select(1)
    app.refresh_published()
    app.update_idletasks()
    app.update()
    time.sleep(1.2)
    grab_povilika(REAL / "e3_02_published_tab.png")

    try:
        import povilika_detect_gui as det  # noqa: WPS433
    except Exception as e:
        print("detect import skip:", e)
        app.destroy()
        return

    cfg = app.cfg
    gs = cli.GeoServer(cfg)
    feats = gs.wfs_features("surveys")
    print("surveys", len(feats))
    survey = None
    for f in feats:
        p = f["properties"]
        if p.get("kind") == "raster":
            survey = {
                "farm": p["farm"],
                "field": p["field"],
                "survey_date": p["survey_date"],
                "layer_name": p["layer_name"],
                "title": p.get("title") or p["layer_name"],
            }
            break

    if survey:
        print("detect for", survey["layer_name"])
        dw = det.DetectWindow(app, cfg, survey)
        dw.update_idletasks()
        dw.update()
        time.sleep(2.0)
        grab_povilika(REAL / "e5_01_detect.png")
        dw.destroy()
    else:
        print("no raster survey — skip detect screens")

    app.destroy()
    print("done")


if __name__ == "__main__":
    main()
