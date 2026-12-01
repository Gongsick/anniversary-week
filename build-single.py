#!/usr/bin/env python3
"""index.html (+ ticket.png, bgm.mp3) → index-single.html

티켓과 배경음악을 파일 안에 넣은 단일 파일 사본을 다시 만듭니다.
본문(index.html)을 고친 뒤 이 스크립트를 돌리면 두 파일이 다시 같은 내용이 됩니다.

    python3 build-single.py

- 이미 있는 index-single.html 에서 두 data URI 를 그대로 재사용합니다(미디어가 바뀌지 않았다면 결과가 동일).
- 재사용할 사본이 없으면 ticket.png → JPEG, bgm.mp3 → base64 로 새로 인코딩합니다(Pillow 필요).
"""
import base64
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.html")
OUT = os.path.join(HERE, "index-single.html")
IMG_REF = 'src="./ticket.png"'
AUD_REF = 'src="./bgm.mp3"'


def existing_assets():
    if not os.path.exists(OUT):
        return None, None
    old = open(OUT, encoding="utf-8").read()
    m = re.search(r'src="(data:image/[^"]+)"', old)
    a = re.search(r'<audio id="bgm" src="(data:[^"]+)"', old)
    if m and a:
        return m.group(1), a.group(1)
    return None, None


def encode_assets():
    from PIL import Image

    im = Image.open(os.path.join(HERE, "ticket.png")).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88, optimize=True, progressive=True)
    img = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

    with open(os.path.join(HERE, "bgm.mp3"), "rb") as f:
        aud = "data:audio/mpeg;base64," + base64.b64encode(f.read()).decode()
    return img, aud


def main():
    html = open(SRC, encoding="utf-8").read()
    img, aud = existing_assets()
    if not img or not aud:
        img, aud = encode_assets()

    for ref in (IMG_REF, AUD_REF):
        if html.count(ref) != 1:
            sys.exit("index.html 안에서 %s 를 한 번만 찾을 수 있어야 합니다 (발견 %d회)." % (ref, html.count(ref)))

    html = html.replace(IMG_REF, 'src="' + img + '"').replace(AUD_REF, 'src="' + aud + '"')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("index-single.html 생성 완료 — %.1f MB" % (len(html.encode()) / 1048576))


if __name__ == "__main__":
    main()
