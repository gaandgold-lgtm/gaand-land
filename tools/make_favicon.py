#!/usr/bin/env python3
"""가앤부동산 파비콘 생성 — og.png의 퍼플 배지 + 아이보리 지붕 + GA& 로고 스타일.

출력 (work/gaand-land/ 루트):
  favicon.ico (16/32/48 멀티사이즈, 지붕 마크), favicon-32x32.png,
  favicon-192x192.png (GA& 포함), apple-touch-icon.png (180, 꽉 찬 정사각형)

작은 크기(16/32/48)는 "GA&" 글자가 뭉개지므로 지붕 마크만 굵게 그린다.
48px에서도 & 가 S처럼 보여 글자를 빼는 쪽이 브랜드에 안전하다.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_BOLD = "/workspace/work/phone-banner/fonts/Pretendard-ExtraBold.otf"

PURPLE = (74, 47, 107)     # og.png 배지색 #4A2F6B
IVORY = (247, 242, 236)    # og.png 아이보리 #F7F2EC

SS = 8  # 슈퍼샘플 배수


def draw_mark(size, radius_ratio, roof_apex_y, roof_end_y, roof_half_w,
              roof_stroke, text_cap, text_y, tracking,
              roof=True, text=True, full_bleed=False):
    """size 픽셀 정사각 아이콘을 그려 RGBA로 돌려준다."""
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    r = 0 if full_bleed else int(round(radius_ratio * S))
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=PURPLE + (255,))

    if roof:
        ax = S / 2
        ay = roof_apex_y * S
        lx, rx = (0.5 - roof_half_w) * S, (0.5 + roof_half_w) * S
        ly = ry = roof_end_y * S
        t = max(1, int(round(roof_stroke * S)))
        d.line([(lx, ly), (ax, ay), (rx, ry)], fill=IVORY + (255,),
               width=t, joint="curve")

    if text:
        fsize = int(round((text_cap * S) / 0.70))  # Pretendard 대문자 높이 ≈ 0.70 em
        f = ImageFont.truetype(FONT_BOLD, fsize)
        s = "GA&"
        widths, boxes = [], []
        for ch in s:
            b = d.textbbox((0, 0), ch, font=f)
            boxes.append(b)
            widths.append(b[2] - b[0])
        tr = tracking * fsize
        total = sum(widths) + tr * (len(s) - 1)
        x = (S - total) / 2
        for ch, w, b in zip(s, widths, boxes):
            d.text((x - b[0], text_y * S - b[3] / 2), ch, font=f,
                   fill=IVORY + (255,))
            x += w + tr

    return img.resize((size, size), Image.LANCZOS)


# 192 / 180 : og.png 비율 그대로 (지붕 + GA&)
LARGE = dict(radius_ratio=0.155,
             roof_apex_y=0.205, roof_end_y=0.435, roof_half_w=0.335,
             roof_stroke=0.058,
             text_cap=0.18, text_y=0.71, tracking=-0.025)

# 48 이하 : 지붕 마크만, 넓고 굵게 (16px에서도 또렷)
MARK = dict(radius_ratio=0.16,
            roof_apex_y=0.27, roof_end_y=0.72, roof_half_w=0.32,
            roof_stroke=0.145,
            text_cap=0.0, text_y=0.0, tracking=0.0,
            text=False)

# 16px은 한 픽셀이 크므로 조금 더 굵게
MARK16 = dict(radius_ratio=0.16,
              roof_apex_y=0.30, roof_end_y=0.71, roof_half_w=0.28,
              roof_stroke=0.15,
              text_cap=0.0, text_y=0.0, tracking=0.0,
              text=False)


def build():
    out = {}
    out[192] = draw_mark(192, **LARGE)
    out[180] = draw_mark(180, full_bleed=True, **LARGE)
    for s in (32, 48):
        out[s] = draw_mark(s, **MARK)
    out[16] = draw_mark(16, **MARK16)

    out[192].save(os.path.join(ROOT, "favicon-192x192.png"))
    out[32].save(os.path.join(ROOT, "favicon-32x32.png"))
    out[180].save(os.path.join(ROOT, "apple-touch-icon.png"))

    ico_path = os.path.join(ROOT, "favicon.ico")
    # append_images 로 16/32 는 전용 픽셀 렌더를 그대로 넣는다(자동 축소 방지)
    out[48].save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)],
                 append_images=[out[16], out[32]])

    # 검증용 프리뷰 시트
    sheet = Image.new("RGBA", (720, 400), (255, 255, 255, 255))
    for i, (s, pos) in enumerate([(192, (30, 30)), (48, (250, 30)),
                                  (32, (320, 30)), (16, (370, 30)),
                                  (180, (430, 30))]):
        sheet.paste(out[s], pos, out[s])
    x, y = 30, 260
    for s in (16, 32, 48):
        z = out[s].resize((s * 6, s * 6), Image.NEAREST)
        bg = Image.new("RGBA", z.size, (255, 255, 255, 255))
        bg.paste(z, (0, 0), z)
        sheet.paste(bg, (x, y))
        x += s * 6 + 20
    sheet.save(os.path.join(HERE, "preview-sheet.png"))
    print("done")


if __name__ == "__main__":
    build()
