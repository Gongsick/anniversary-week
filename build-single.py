#!/usr/bin/env python3
"""index.html (+ ticket.png, bgm.mp3, photos/1208·1211/line-*.png, videos/1215 포스터) → index-single.html

티켓·배경음악·손글씨 줄(12/8 24줄, 12/11 23줄)과 12/15 영상 포스터를 파일 안에 넣은 단일 파일 사본을 다시 만듭니다.
12/15 영상(15MB)은 파일에 넣지 않고 배포본(gongsick.github.io/anniversary-week/videos/1215.mp4)을 가리킵니다.
본문(index.html)을 고친 뒤 이 스크립트를 돌리면 두 파일이 다시 같은 내용이 됩니다.

    python3 build-single.py

- 이미 있는 index-single.html 에서 티켓·BGM data URI 를 그대로 재사용합니다(미디어가 바뀌지 않았다면 결과가 동일).
- 재사용할 사본이 없으면 ticket.png → JPEG, bgm.mp3 → base64 로 새로 인코딩합니다(Pillow 필요).
- 손글씨 줄은 매번 새로 base64 로 넣습니다(작아서 빠릅니다). window.__AW_LINES 에
  '날짜/줄번호'(예: "1211/7") 키로 들어가고, index.html 의 lineSrc() 가 이 값을 먼저 씁니다.
"""
import base64
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.html")
OUT = os.path.join(HERE, "index-single.html")
LINES_DIRS = [("1208", os.path.join(HERE, "photos", "1208"), 24),
              ("1211", os.path.join(HERE, "photos", "1211"), 23)]
IMG_REF = 'src="./ticket.png"'
AUD_REF = 'src="./bgm.mp3"'
# 12/15 영상편지(15MB)는 파일 안에 넣으면 20MB를 넘겨 카톡으로 보내기 어렵습니다.
# 단일 파일에서는 배포본의 영상을 가리키게 하고, 작은 포스터만 파일 안에 넣습니다.
VIDEO_REF = "video: 'videos/1215.mp4'"
VIDEO_ABS = "video: 'https://gongsick.github.io/anniversary-week/videos/1215.mp4'"
POSTER_REF = "poster: 'videos/1215-poster.jpg'"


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


def lines_script():
    """손글씨 PNG들을 data URI 로 묶은 script — 종이 사본 없이도 편지가 그대로 열립니다."""
    items = []
    for day, folder, count in LINES_DIRS:
        for i in range(1, count + 1):
            path = os.path.join(folder, "line-%02d.png" % i)
            if not os.path.isfile(path):
                return ""
            with open(path, "rb") as f:
                items.append('"%s/%d":"data:image/png;base64,%s"' %
                             (day, i, base64.b64encode(f.read()).decode()))
    return "<script>window.__AW_LINES={" + ",".join(items) + "};</script>\n"


def main():
    html = open(SRC, encoding="utf-8").read()
    img, aud = existing_assets()
    if not img or not aud:
        img, aud = encode_assets()

    for ref in (IMG_REF, AUD_REF):
        if html.count(ref) != 1:
            sys.exit("index.html 안에서 %s 를 한 번만 찾을 수 있어야 합니다 (발견 %d회)." % (ref, html.count(ref)))

    html = html.replace(IMG_REF, 'src="' + img + '"').replace(AUD_REF, 'src="' + aud + '"')

    # 12/15 영상편지: 영상은 배포본 URL, 포스터는 파일 안에
    if html.count(VIDEO_REF) == 1:
        html = html.replace(VIDEO_REF, VIDEO_ABS)
    poster_path = os.path.join(HERE, "videos", "1215-poster.jpg")
    if html.count(POSTER_REF) == 1 and os.path.isfile(poster_path):
        with open(poster_path, "rb") as f:
            html = html.replace(POSTER_REF, "poster: 'data:image/jpeg;base64," +
                                base64.b64encode(f.read()).decode() + "'")

    lines = lines_script()
    if lines and html.count("</head>") == 1:
        html = html.replace("</head>", lines + "</head>")
    else:
        print("경고: 손글씨 줄을 넣지 못했습니다 — 단일 파일에서는 photos/1208·1211/ 상대 경로로 동작합니다.")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("index-single.html 생성 완료 — %.1f MB (손글씨 %s)" %
          (len(html.encode()) / 1048576, "내장" if lines else "상대 경로"))


if __name__ == "__main__":
    main()
