#!/usr/bin/env python3
"""Capture DetectWindow screenshots for the Word guide."""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from PIL import Image
from Xlib import X, display

import povilika_cli as cli
import povilika_detect_gui as det
import povilika_gui as gui

REAL = Path(__file__).resolve().parent / "screens" / "real"
REAL.mkdir(parents=True, exist_ok=True)


def grab_matching(path: Path, prefer_w: int = 1100) -> None:
    d = display.Display()
    root = d.screen().root
    hits: list = []

    def walk(w):
        try:
            cls = w.get_wm_class() or ()
        except Exception:
            cls = ()
        joined = " ".join(str(c) for c in cls).lower()
        if "detect" in joined or "povilika" in joined:
            hits.append(w)
        try:
            for c in w.query_tree().children:
                walk(c)
        except Exception:
            pass

    walk(root)
    scored = []
    for w in hits:
        try:
            g = w.get_geometry()
            scored.append((g.width * g.height, g.width, w, w.get_wm_class()))
        except Exception:
            pass
    scored.sort(reverse=True)
    last_err = None
    for _area, ww, w, cls in scored:
        if ww < prefer_w - 50:
            continue
        try:
            g = w.get_geometry()
            raw = w.get_image(0, 0, g.width, g.height, X.ZPixmap, 0xFFFFFFFF)
            img = Image.frombytes("RGB", (g.width, g.height), raw.data, "raw", "BGRX")
            img.save(path)
            print("saved", path, img.size, cls)
            return
        except Exception as e:
            last_err = e
            print("skip", cls, e)
    raise RuntimeError(f"could not grab detect window: {last_err}; scored={scored}")


def main() -> None:
    cfg = cli.Config.from_env(Path("/home/engineeringteam/geoserver/server/.env"))
    gs = cli.GeoServer(cfg)
    survey = None
    for f in gs.wfs_features("surveys"):
        p = f["properties"]
        if p.get("layer_name") == "grelka_grelkargb_cut_20261006":
            survey = {
                "farm": p["farm"],
                "field": p["field"],
                "survey_date": str(p["survey_date"]),
                "layer_name": p["layer_name"],
                "file_path": p["file_path"],
                "title": p.get("title") or p["layer_name"],
            }
            break
    if not survey:
        raise SystemExit("survey not found")

    app = gui.App()
    app.update_idletasks()
    app.update()
    dw = det.DetectWindow(app, cfg, survey)
    dw.geometry("+60+30")
    dw.update_idletasks()
    dw.update()
    time.sleep(1.2)
    grab_matching(REAL / "e5_01_detect.png")

    dw.calculate()
    for i in range(120):
        app.update()
        time.sleep(0.25)
        txt = dw.result.get()
        if i % 12 == 0:
            print(i, txt[:140])
        low = txt.lower()
        if (
            any(k in low for k in ("очаг", "га", "кандидат", "ошибка", "не найден"))
            and "подберите" not in low
        ):
            break
    print("final:", dw.result.get())
    dw.update()
    time.sleep(0.5)
    grab_matching(REAL / "e5_02_detect_result.png")
    dw.destroy()
    app.destroy()
    print("done")


if __name__ == "__main__":
    main()
