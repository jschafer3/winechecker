#!/usr/bin/env python3
"""Download small lot thumbnails (90x120 JPEG) to site/thumbs/<lot_id>.jpg.
Input: data/<id>/images.json {lot_id: full image URL} (read from public lot pages in a browser).
Run: python3 pipeline/thumbs.py 187
"""
import json, os, sys, time, urllib.request
aid = sys.argv[1] if len(sys.argv) > 1 else "187"
imgs = json.load(open(f"data/{aid}/images.json"))
os.makedirs("site/thumbs", exist_ok=True)
ok = 0
for lid, url in imgs.items():
    if not url: continue
    out = f"site/thumbs/{lid}.jpg"
    if os.path.exists(out): ok += 1; continue
    try:
        with urllib.request.urlopen(url + "?x-oss-process=image/resize,m_fill,h_120,w_90/quality,q_70", timeout=20) as r:
            open(out, "wb").write(r.read()); ok += 1
    except Exception as e:
        print("fail", lid, e)
    time.sleep(0.2)
print(ok, "thumbs")
