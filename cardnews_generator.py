#!/usr/bin/env python3
"""카드뉴스 PNG 생성기 (코드 전용)
- Noto Sans KR 가변 폰트
- 1:1 세이프존 (YouTube/LinkedIn 크롭 대응)
- 커버: 다크레드 글로우 배경
- 콘텐츠/CTA: 글로우 배경 또는 로컬 이미지(bg_image) + 다크 오버레이
- 사진 프레임: 로컬 이미지(photo) 또는 빈 플레이스홀더(photo_hint)
"""

import json
import os
import sys
import re
import argparse
from datetime import date
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# ============================================================
# 상수
# ============================================================
W, H = 1080, 1350
PAD = 72
TEXT_W = W - 2 * PAD

# 1:1 세이프존 (중앙 기준)
SAFE_TOP = (H - W) // 2       # 135
SAFE_BOTTOM = SAFE_TOP + W    # 1215
SAFE_H = W                    # 1080

COLORS = {
    "white": (255, 255, 255),
    "accent": (190, 35, 35),
    "accent_bright": (230, 65, 55),
    "gray": (160, 165, 175),
    "dark_gray": (80, 80, 90),
    "light_gray": (215, 215, 225),
    "source_gray": (115, 115, 125),
    "divider": (65, 25, 25),
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(SCRIPT_DIR, "fonts", "PretendardVariable.ttf")
NOTO_FONT_PATH = os.path.join(SCRIPT_DIR, "fonts", "NotoSansKR-Variable.ttf")

GLOW_PRESETS = [
    [(540, 400, 550, 90), (180, 1050, 400, 50)],
    [(820, 320, 480, 75), (260, 980, 520, 55)],
    [(280, 500, 560, 80), (770, 1020, 420, 50)],
    [(540, 650, 600, 85), (120, 220, 380, 45)],
    [(720, 480, 500, 75), (220, 880, 460, 55)],
    [(400, 350, 520, 80), (680, 1050, 440, 50)],
]

# ============================================================
# 폰트 — Pretendard Variable (ExtraBold 중심)
# ============================================================
def load_font(size, weight=b"ExtraBold", font_path=FONT_PATH):
    f = ImageFont.truetype(font_path, size)
    f.set_variation_by_name(weight)
    return f


def load_fonts():
    return {
        "title": load_font(80, b"ExtraBold"),
        "headline": load_font(56, b"ExtraBold"),
        "summary": load_font(36, b"ExtraBold"),
        "body": load_font(26, b"SemiBold"),
        "action": load_font(28, b"ExtraBold"),
        "subtitle": load_font(28, b"SemiBold"),
        "category": load_font(22, b"ExtraBold"),
        "brand": load_font(18, b"ExtraBold"),
        "handle": load_font(15, b"Medium"),
        "source": load_font(18, b"Medium"),
        "point": load_font(22, b"ExtraBold"),
        "counter": load_font(16, b"SemiBold"),
        "quote_name": load_font(28, b"ExtraBold"),
        "quote_handle": load_font(22, b"Medium"),
        "quote_text": load_font(32, b"Bold"),
        "mono_title": load_font(102, b"ExtraBold"),
        "mono_body": load_font(34, b"SemiBold"),
        "mono_caption": load_font(22, b"Medium"),
    }


# ============================================================
# 텍스트 유틸
# ============================================================
def text_w(text, font):
    if not text:
        return 0
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0]


def line_h(font):
    a, d = font.getmetrics()
    return a + d


def strip_accent(text):
    return re.sub(r"\{/?accent\}", "", text)


def parse_accent_map(text):
    clean = ""
    amap = []
    in_acc = False
    i = 0
    while i < len(text):
        if text[i:i + 8] == "{accent}":
            in_acc = True
            i += 8
        elif text[i:i + 9] == "{/accent}":
            in_acc = False
            i += 9
        else:
            clean += text[i]
            amap.append(in_acc)
            i += 1
    return clean, amap


def draw_rich_line(draw, text, x, y, font, default_c, accent_c):
    parts = re.split(r"(\{accent\}.*?\{/accent\})", text)
    cx = x
    for p in parts:
        if p.startswith("{accent}") and p.endswith("{/accent}"):
            t = p[8:-9]
            draw.text((cx, y), t, font=font, fill=accent_c)
            cx += text_w(t, font)
        elif p:
            draw.text((cx, y), p, font=font, fill=default_c)
            cx += text_w(p, font)
    return cx


def wrap_and_draw(draw, text, x, y, font, spacing, default_c, accent_c, max_w=None, align="left"):
    if max_w is None:
        max_w = W - x - PAD

    center_ref = W // 2
    right_ref = W - PAD

    for raw_line in text.split("\n"):
        if not raw_line.strip():
            y += int(spacing * 0.5)
            continue

        clean_line = strip_accent(raw_line)
        if text_w(clean_line, font) <= max_w:
            lx = x
            if align == "center":
                lx = center_ref - text_w(clean_line, font) // 2
            elif align == "right":
                lx = right_ref - text_w(clean_line, font)
            draw_rich_line(draw, raw_line, lx, y, font, default_c, accent_c)
            y += spacing
        else:
            clean_full, amap = parse_accent_map(raw_line)
            words = clean_full.split(" ")
            lines_info = []
            cur_start = 0
            cur_text = ""
            for word in words:
                test = f"{cur_text} {word}".strip() if cur_text else word
                if text_w(test, font) <= max_w or not cur_text:
                    cur_text = test
                else:
                    lines_info.append((cur_start, cur_start + len(cur_text)))
                    cur_start = cur_start + len(cur_text) + 1
                    cur_text = word
            if cur_text:
                lines_info.append((cur_start, cur_start + len(cur_text)))

            for s, e in lines_info:
                seg_text = clean_full[s:e]
                lx = x
                if align == "center":
                    lx = center_ref - text_w(seg_text, font) // 2
                elif align == "right":
                    lx = right_ref - text_w(seg_text, font)
                cx = lx
                si = s
                while si < e and si < len(clean_full):
                    is_acc = amap[si] if si < len(amap) else False
                    seg = ""
                    while si < e and si < len(amap) and amap[si] == is_acc:
                        seg += clean_full[si]
                        si += 1
                    c = accent_c if is_acc else default_c
                    draw.text((cx, y), seg, font=font, fill=c)
                    cx += text_w(seg, font)
                y += spacing
    return y


# ============================================================
# 배경
# ============================================================
def create_glow_bg(style_idx=0):
    """다크 배경 + 레드 라디얼 글로우."""
    base = Image.new("RGB", (W, H), (10, 5, 5))
    hw, hh = W // 2, H // 2
    glow = Image.new("RGB", (hw, hh), (0, 0, 0))
    draw = ImageDraw.Draw(glow)

    spots = GLOW_PRESETS[style_idx % len(GLOW_PRESETS)]
    for cx, cy, radius, intensity in spots:
        r = min(int(intensity * 0.95), 255)
        g = min(int(intensity * 0.15), 255)
        b = min(int(intensity * 0.10), 255)
        draw.ellipse(
            [cx // 2 - radius // 2, cy // 2 - radius // 2,
             cx // 2 + radius // 2, cy // 2 + radius // 2],
            fill=(r, g, b),
        )

    glow = glow.filter(ImageFilter.GaussianBlur(radius=80))
    glow = glow.resize((W, H), Image.LANCZOS)
    return ImageChops.add(base, glow)


def create_black_bg():
    """순검정 배경 (mono 스타일용)."""
    return Image.new("RGB", (W, H), (0, 0, 0))


def add_light_streak(img, y_pos, intensity=55):
    """수평 라이트 스트릭."""
    streak = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(streak)
    r = min(intensity, 255)
    g = min(int(intensity * 0.18), 255)
    b = min(int(intensity * 0.10), 255)
    draw.rectangle([(0, y_pos - 12), (W, y_pos + 12)], fill=(r, g, b))
    streak = streak.filter(ImageFilter.GaussianBlur(radius=55))
    return ImageChops.add(img, streak)


def apply_dark_overlay(img, opacity=155):
    """사진 위에 반투명 다크 오버레이."""
    rgba = img.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (5, 2, 2, opacity))
    return Image.alpha_composite(rgba, overlay).convert("RGB")


def create_rounded_mask(size, radius):
    """둥근 모서리 마스크 생성."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), (size[0] - 1, size[1] - 1)], radius=radius, fill=255)
    return mask


def place_rounded_photo(base, photo, margin_x=36, margin_top=100, height_ratio=0.75, radius=24):
    """둥근 모서리 이미지를 카드에 배치. 다크 오버레이 + 하단 그라데이션 포함."""
    img_w = W - 2 * margin_x
    img_h = int(H * height_ratio)

    # 비율 맞춰 크롭 + 리사이즈 (상단 기준 크롭 — 인물 얼굴 보존)
    src_w, src_h = photo.size
    target_ratio = img_w / img_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        cropped = photo.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        cropped = photo.crop((0, 0, src_w, new_h))

    resized = cropped.resize((img_w, img_h), Image.LANCZOS)
    resized_rgba = resized.convert("RGBA")

    # 전체 약한 다크 오버레이
    dark_overlay = Image.new("RGBA", (img_w, img_h), (5, 2, 2, 70))
    resized_rgba = Image.alpha_composite(resized_rgba, dark_overlay)

    # 하단 그라데이션 (텍스트 겹침 가독성)
    grad_layer = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad_layer)
    gs = int(img_h * 0.5)
    for gy in range(gs, img_h):
        a = int((gy - gs) / (img_h - gs) * 220)
        gd.line([(0, gy), (img_w, gy)], fill=(10, 5, 5, a))
    resized_rgba = Image.alpha_composite(resized_rgba, grad_layer)

    # 둥근 마스크 적용 후 배치
    mask = create_rounded_mask((img_w, img_h), radius)
    base.paste(resized_rgba.convert("RGB"), (margin_x, margin_top), mask)

    return base, margin_top + img_h


# ============================================================
# 콘텐츠 사진 프레임 (둥근 모서리 + 드롭 쉐도우)
# ============================================================
PHOTO_SHADOW_OFFSET = 8
PHOTO_SHADOW_BLUR = 18
PHOTO_SHADOW_ALPHA = 110
PHOTO_RADIUS = 18
PHOTO_SHADOW_PAD = PHOTO_SHADOW_OFFSET + PHOTO_SHADOW_BLUR


def create_photo_frame(photo_img, frame_w, frame_h):
    """둥근 모서리 + 드롭 쉐도우 사진 프레임 생성. RGBA 이미지 반환."""
    radius = PHOTO_RADIUS
    s_off = PHOTO_SHADOW_OFFSET
    s_blur = PHOTO_SHADOW_BLUR
    s_alpha = PHOTO_SHADOW_ALPHA

    # 크롭 + 리사이즈
    src_w, src_h = photo_img.size
    target_ratio = frame_w / frame_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        cropped = photo_img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        cropped = photo_img.crop((0, top, src_w, top + new_h))
    resized = cropped.resize((frame_w, frame_h), Image.LANCZOS)

    # 캔버스 (쉐도우 여백 포함)
    pad = PHOTO_SHADOW_PAD
    cw, ch = frame_w + pad * 2, frame_h + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # 드롭 쉐도우
    shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [(pad + s_off, pad + s_off),
         (pad + s_off + frame_w - 1, pad + s_off + frame_h - 1)],
        radius=radius, fill=(0, 0, 0, s_alpha),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=s_blur))
    canvas = Image.alpha_composite(canvas, shadow)

    # 둥근 모서리 사진
    mask = Image.new("L", (frame_w, frame_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [(0, 0), (frame_w - 1, frame_h - 1)], radius=radius, fill=255,
    )
    photo_rgba = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    photo_rgba.paste(resized.convert("RGBA"), (0, 0), mask)
    canvas.paste(photo_rgba, (pad, pad), photo_rgba)
    return canvas


def get_photo_layout(text_align, text_valign, photo_position=None):
    """텍스트 위치 기반 사진 배치 자동 계산. (x, y, w, h, position) 반환."""
    if not photo_position or photo_position == "auto":
        if text_valign == "top":
            photo_position = "bottom"
        elif text_valign == "bottom":
            photo_position = "top"
        elif text_align == "center":
            photo_position = "top"
        else:
            # middle+left/right: 사진 없음 (텍스트만)
            return 0, 0, 0, 0, "none"

    profile_y = get_profile_top_y()

    if photo_position in ("top", "bottom"):
        # 상/하 배치: 텍스트 왼쪽 정렬에 맞춤
        pw = W - 2 * PAD  # 텍스트 영역과 동일한 너비
        ph = int(pw * 0.58)
        px = PAD  # 텍스트 왼쪽과 일직선 정렬

        if photo_position == "top":
            py = SAFE_TOP + 80
        else:
            py = profile_y - 50 - ph + int(H * 0.05)  # 5% 위로 (텍스트와 ~10% 이격)
            py = max(py, SAFE_TOP + 80)

    else:  # left / right — 사용하지 않음
        return 0, 0, 0, 0, "none"

    # 1:1 세이프존 클램프
    py = max(py, SAFE_TOP + 10)
    if py + ph > SAFE_BOTTOM - 10:
        ph = SAFE_BOTTOM - 10 - py

    return px, py, pw, ph, photo_position


def place_content_photo(img, photo_img, text_align, text_valign, photo_position=None):
    """콘텐츠 카드에 둥근 프레임 사진 배치."""
    px, py, pw, ph, pos = get_photo_layout(text_align, text_valign, photo_position)

    if pos == "none":
        return img  # middle+left/right: 사진 스킵

    frame = create_photo_frame(photo_img, pw, ph)
    pad = PHOTO_SHADOW_PAD

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(frame, (px - pad, py - pad), frame)
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def place_placeholder_frame(img, text_end_y, text_valign="top", headline_start_y=None):
    """텍스트 위치 기반 빈 라운드 프레임 배치 (캔바에서 이미지 넣을 자리).
    - text_valign="top": 본문 아래에 프레임 배치 (text_end_y + gap)
    - text_valign="bottom": 헤드라인 위에 프레임 배치 (headline_start_y - gap - ph)
    """
    gap = 30  # 텍스트와 프레임 사이 간격

    pw = 930   # 고정 너비
    ph = 480   # 고정 높이
    px = (W - pw) // 2  # 가운데 정렬

    if text_valign == "bottom" and headline_start_y is not None:
        # 텍스트가 아래에 있을 때: 헤드라인 위에 프레임 배치
        py = headline_start_y - gap - ph
    else:
        # 텍스트가 위에 있을 때: 본문 아래에 프레임 배치
        py = text_end_y + gap

    # 세이프존 클램프
    py = max(py, SAFE_TOP + 10)
    if py + ph > SAFE_BOTTOM - 10:
        ph = SAFE_BOTTOM - 10 - py

    if ph < 80:
        return img  # 공간 부족하면 스킵

    radius = PHOTO_RADIUS
    pad = PHOTO_SHADOW_PAD
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 드롭 쉐도우
    shadow = Image.new("RGBA", (pw + pad * 2, ph + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [(pad + PHOTO_SHADOW_OFFSET, pad + PHOTO_SHADOW_OFFSET),
         (pad + PHOTO_SHADOW_OFFSET + pw - 1, pad + PHOTO_SHADOW_OFFSET + ph - 1)],
        radius=radius, fill=(0, 0, 0, PHOTO_SHADOW_ALPHA),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=PHOTO_SHADOW_BLUR))
    layer.paste(shadow, (px - pad, py - pad), shadow)

    # 빈 프레임 (반투명 어두운 채움 + 밝은 테두리)
    d.rounded_rectangle(
        [(px, py), (px + pw - 1, py + ph - 1)],
        radius=radius, fill=(20, 12, 12, 100), outline=(255, 255, 255, 50), width=2,
    )

    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


# ============================================================
# 소셜 미디어 인용 위젯 (글래스모피즘)
# ============================================================
def _draw_verified_badge(draw, x, y, size=22):
    """트위터/쓰레드 스타일 인증 배지 (파란 원 + 흰색 체크)."""
    cx, cy = x + size // 2, y + size // 2
    r = size // 2
    draw.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=(29, 155, 240))
    # 체크마크 (간단한 라인)
    s = size * 0.25
    pts = [
        (cx - s * 0.9, cy + s * 0.1),
        (cx - s * 0.2, cy + s * 0.7),
        (cx + s * 1.0, cy - s * 0.6),
    ]
    draw.line(pts, fill=(255, 255, 255), width=max(2, size // 8))


def _load_quote_profile(path, size=52):
    """인용 위젯용 프로필 이미지를 원형으로 로드."""
    if not path or not os.path.exists(path):
        return None
    try:
        prof = Image.open(path).convert("RGBA")
        prof = prof.resize((size, size), Image.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).ellipse([(0, 0), (size - 1, size - 1)], fill=255)
        result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        result.paste(prof, (0, 0), mask)
        return result
    except Exception:
        return None


def _make_initial_circle(name, size=52):
    """이니셜 원형 프로필 (프로필 이미지 없을 때)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([(0, 0), (size - 1, size - 1)], fill=(55, 55, 65))
    initial = name[0].upper() if name else "?"
    f = load_font(size // 2, b"Bold")
    tw = text_w(initial, f)
    th = line_h(f)
    d.text(((size - tw) // 2, (size - th) // 2), initial, font=f, fill=(255, 255, 255))
    return img


def render_quote_widget(fonts, quote_data, widget_w=860):
    """글래스모피즘 인용 위젯을 RGBA 이미지로 생성.
    Returns: (widget_img, widget_w, widget_h)
    """
    pad = 40
    profile_size = 52
    badge_size = 22
    inner_w = widget_w - 2 * pad

    f_name = fonts["quote_name"]
    f_handle = fonts["quote_handle"]
    f_text = fonts["quote_text"]

    name = quote_data.get("name", "")
    handle = quote_data.get("handle", "")
    qt = quote_data.get("text", "")
    verified = quote_data.get("verified", False)

    # 인용 텍스트 줄바꿈 계산
    text_sp = int(line_h(f_text) * 1.25)
    quote_lines = []
    for raw_line in qt.split("\n"):
        if not raw_line.strip():
            quote_lines.append("")
            continue
        words = raw_line.split(" ")
        cur = ""
        for word in words:
            test = f"{cur} {word}".strip() if cur else word
            if text_w(test, f_text) <= inner_w or not cur:
                cur = test
            else:
                quote_lines.append(cur)
                cur = word
        if cur:
            quote_lines.append(cur)

    # 높이 계산
    profile_area_h = max(profile_size, line_h(f_name) + line_h(f_handle) + 2)
    gap_after_profile = 24
    text_h = len(quote_lines) * text_sp
    total_h = pad + profile_area_h + gap_after_profile + text_h + pad

    # RGBA 캔버스
    canvas = Image.new("RGBA", (widget_w, total_h), (0, 0, 0, 0))

    # 글래스모피즘 배경: 반투명 검정 + 미세 테두리
    glass = Image.new("RGBA", (widget_w, total_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    radius = 24
    gd.rounded_rectangle(
        [(0, 0), (widget_w - 1, total_h - 1)],
        radius=radius,
        fill=(15, 12, 12, 190),
        outline=(255, 255, 255, 35),
        width=1,
    )
    canvas = Image.alpha_composite(canvas, glass)

    # 내부 미세 글로우 (상단 하이라이트)
    highlight = Image.new("RGBA", (widget_w, total_h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(highlight)
    hd.rounded_rectangle(
        [(1, 1), (widget_w - 2, min(60, total_h // 3))],
        radius=radius,
        fill=(255, 255, 255, 8),
    )
    canvas = Image.alpha_composite(canvas, highlight)

    draw = ImageDraw.Draw(canvas)

    # 프로필 이미지
    cx, cy = pad, pad
    profile_path = quote_data.get("profile_image")
    prof_img = _load_quote_profile(profile_path, profile_size)
    if not prof_img:
        prof_img = _make_initial_circle(name, profile_size)
    canvas.paste(prof_img, (cx, cy), prof_img)

    # 유저네임 + 인증배지
    tx = cx + profile_size + 14
    name_y = cy + (profile_size - line_h(f_name) - line_h(f_handle) - 2) // 2
    draw.text((tx, name_y), name, font=f_name, fill=(255, 255, 255))
    name_end_x = tx + text_w(name, f_name)

    if verified:
        badge_x = name_end_x + 6
        badge_y = name_y + (line_h(f_name) - badge_size) // 2
        _draw_verified_badge(draw, badge_x, badge_y, badge_size)

    # 핸들
    handle_y = name_y + line_h(f_name) + 2
    draw.text((tx, handle_y), handle, font=f_handle, fill=(140, 140, 150))

    # 인용 텍스트
    qy = cy + profile_area_h + gap_after_profile
    for ql in quote_lines:
        if ql:
            draw.text((pad, qy), ql, font=f_text, fill=(255, 255, 255))
        qy += text_sp

    return canvas, widget_w, total_h


def place_quote_widget(img, card, fonts, text_end_y, text_valign="top", headline_start_y=None):
    """콘텐츠 카드에 인용 위젯 배치. 빈 공간의 세로 중앙에 배치."""
    quote_data = card.get("quote", {})
    widget_w = 860

    widget_img, ww, wh = render_quote_widget(fonts, quote_data, widget_w)

    px = (W - ww) // 2  # 가운데 정렬
    profile_top = get_profile_top_y()
    point_area_bottom = SAFE_TOP + 60 + 30  # POINT 라벨 영역 끝

    if text_valign == "bottom" and headline_start_y is not None:
        # 글이 아래: POINT 영역 끝 ~ 헤드라인 시작 사이의 중앙
        top_bound = point_area_bottom
        bottom_bound = headline_start_y
        available = bottom_bound - top_bound
        py = top_bound + (available - wh) // 2
    elif text_valign == "middle" and headline_start_y is not None:
        # 글이 중앙: 위/아래 중 넓은 쪽에 배치
        space_above = headline_start_y - point_area_bottom
        space_below = profile_top - text_end_y
        if space_above >= space_below and space_above >= wh:
            # 위쪽 공간이 더 넓음
            top_bound = point_area_bottom
            bottom_bound = headline_start_y
            available = bottom_bound - top_bound
            py = top_bound + (available - wh) // 2
        else:
            # 아래쪽 공간 사용
            top_bound = text_end_y
            bottom_bound = profile_top
            available = bottom_bound - top_bound
            py = top_bound + (available - wh) // 2
    else:
        # 글이 위: 본문 끝 ~ 프로필 시작 사이의 중앙
        top_bound = text_end_y
        bottom_bound = profile_top
        available = bottom_bound - top_bound
        py = top_bound + (available - wh) // 2

    # 세이프존 클램프
    py = max(py, SAFE_TOP + 10)
    if py + wh > SAFE_BOTTOM - 10:
        wh_clamp = SAFE_BOTTOM - 10 - py
        if wh_clamp < 80:
            return img
        widget_img = widget_img.crop((0, 0, ww, wh_clamp))

    # 드롭 쉐도우
    s_pad = PHOTO_SHADOW_PAD
    shadow_canvas = Image.new("RGBA", (ww + s_pad * 2, wh + s_pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(shadow_canvas).rounded_rectangle(
        [(s_pad + PHOTO_SHADOW_OFFSET, s_pad + PHOTO_SHADOW_OFFSET),
         (s_pad + PHOTO_SHADOW_OFFSET + ww - 1, s_pad + PHOTO_SHADOW_OFFSET + wh - 1)],
        radius=24, fill=(0, 0, 0, 80),
    )
    shadow_canvas = shadow_canvas.filter(ImageFilter.GaussianBlur(radius=PHOTO_SHADOW_BLUR))

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(shadow_canvas, (px - s_pad, py - s_pad), shadow_canvas)
    layer.paste(widget_img, (px, py), widget_img)

    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


# ============================================================
# 3D 아이콘 (커버 전용, 로컬 이미지 기반)
# ============================================================
def screen_blend(base, layer):
    """스크린 블렌드."""
    return ImageChops.invert(
        ImageChops.multiply(ImageChops.invert(base), ImageChops.invert(layer))
    )


def place_icon(base, icon, center_y, size=400):
    """3D 아이콘을 스크린 블렌드로 배치."""
    w, h = icon.size
    sq = min(w, h)
    left = (w - sq) // 2
    top = (h - sq) // 2
    icon = icon.crop((left, top, left + sq, top + sq))
    icon = icon.resize((size, size), Image.LANCZOS)

    layer = Image.new("RGB", (W, H), (0, 0, 0))
    ix = (W - size) // 2
    iy = center_y - size // 2
    layer.paste(icon, (ix, iy))
    return screen_blend(base, layer)


# ============================================================
# 장식
# ============================================================
def draw_accent_line(draw, y, x_start=None, length=80, width=3, color=None):
    if x_start is None:
        x_start = PAD
    draw.line([(x_start, y), (x_start + length, y)], fill=color or COLORS["accent"], width=width)


def draw_divider(draw, y, x1=None, x2=None):
    x1 = x1 or PAD
    x2 = x2 or (W - PAD)
    draw.line([(x1, y), (x2, y)], fill=COLORS["divider"], width=1)


# ============================================================
# 공통 요소
# ============================================================
PROFILE_PATH = os.path.join(os.path.dirname(__file__), "assets", "profile.jpg")
PROFILE_NAME = "투쏠ㅣAI 에이전트"
PROFILE_HANDLE = "@ai_tusol"


def _load_profile_circle(size=36):
    """프로필 이미지를 원형으로 크롭하여 반환."""
    if not os.path.exists(PROFILE_PATH):
        return None
    prof = Image.open(PROFILE_PATH).convert("RGBA")
    prof = prof.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([(0, 0), (size - 1, size - 1)], fill=255)
    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(prof, (0, 0), mask)
    return result


def get_profile_top_y():
    """프로필 영역 상단 Y 좌표를 반환 (텍스트 겹침 방지용)."""
    prof_size = 36
    return H - 48 - prof_size - int(H * 0.03)


def draw_common(img, draw, idx, total, fonts):
    # 인스타 프로필 스타일 브랜드 (하단)
    prof_size = 36
    prof_img = _load_profile_circle(prof_size)
    brand_y = get_profile_top_y()
    if prof_img:
        img.paste(prof_img, (PAD, brand_y), prof_img)
    text_x = PAD + prof_size + 10
    name_font = fonts["brand"]
    handle_font = fonts.get("handle", name_font)
    draw.text((text_x, brand_y + 2), PROFILE_NAME, font=name_font, fill=(255, 255, 255))
    draw.text((text_x, brand_y + 2 + line_h(name_font) + 1), PROFILE_HANDLE, font=handle_font, fill=COLORS["gray"])


# ============================================================
# 커버 카드 — 글로우 + 3D 아이콘
# ============================================================
def render_cover(img, card, fonts, icon=None):
    if icon:
        icon_cy = SAFE_TOP + 280   # 세이프존 상단 기준
        img = place_icon(img, icon, center_y=icon_cy, size=480)

    f_cat = fonts["category"]
    f_title = fonts["title"]
    f_sub = fonts["subtitle"]

    title_sp = int(line_h(f_title) * 0.9)
    sub_sp = int(line_h(f_sub) * 1.125)

    cat_h = line_h(f_cat) + 16
    title_clean = strip_accent(card.get("title", ""))
    t_lines = len(title_clean.split("\n"))
    title_h = t_lines * title_sp
    sub_clean = strip_accent(card.get("subtitle", ""))
    sub_h = line_h(f_sub) * max(len(sub_clean.split("\n")), 1) if sub_clean else 0

    total_h = cat_h + title_h + 16 + sub_h
    # 세이프존 하단에서 충분한 여백 두고 배치 (1:1 크롭 안쪽)
    sy = SAFE_BOTTOM - 150 - total_h

    # 하단 그라데이션 오버레이
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    grad_start = sy - 150
    for gy in range(max(0, grad_start), H):
        alpha = min(int((gy - grad_start) / 350 * 200), 200)
        ov_draw.line([(0, gy), (W, gy)], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    draw_accent_line(draw, sy - 20, length=80)

    draw.text((PAD, sy), card.get("category", ""), font=f_cat, fill=COLORS["accent"])
    y = sy + cat_h

    y = wrap_and_draw(
        draw, card.get("title", ""), PAD, y, f_title, title_sp,
        COLORS["white"], COLORS["accent_bright"],
    )
    y += 16

    if card.get("subtitle"):
        wrap_and_draw(
            draw, card["subtitle"], PAD, y, f_sub, sub_sp,
            COLORS["gray"], COLORS["accent_bright"],
        )

    return img


# ============================================================
# 콘텐츠 카드 — 사진 배경
# ============================================================
def _parse_hex_color(hex_str):
    hex_str = hex_str.lstrip("#")
    return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))


def render_content(img, card, fonts):
    draw = ImageDraw.Draw(img)

    # 카드별 accent 색상 오버라이드
    accent_override = card.get("accent_color")
    if accent_override:
        ac = _parse_hex_color(accent_override) if isinstance(accent_override, str) else tuple(accent_override)
        ac_bright = ac
    else:
        ac = COLORS["accent"]
        ac_bright = COLORS["accent_bright"]

    text_align = card.get("text_align", "left")
    text_valign = card.get("text_valign", "middle")

    f_point = fonts["point"]
    f_hl = fonts["headline"]
    f_body = fonts["body"]

    hl_sp = int(line_h(f_hl) * 0.9)
    body_sp = int(line_h(f_body) * 1.18)

    # 포인트 라벨 위치 (정렬에 따라)
    point_text = card.get("point", "")
    if text_align == "right":
        px = W - PAD - text_w(point_text, f_point)
    else:
        px = PAD
    draw.text((px, SAFE_TOP + 15), point_text, font=f_point, fill=ac)

    # 콘텐츠 높이 계산
    hl_clean = strip_accent(card.get("headline", ""))
    hl_lines = max(len(hl_clean.split("\n")), 1)
    hl_h = hl_lines * hl_sp
    accent_gap = 40

    body_h = 0
    if "body" in card:
        body_clean = strip_accent(card["body"])
        body_lines = len(body_clean.split("\n"))
        body_h = body_lines * body_sp
    elif "bullets" in card:
        body_h = len(card["bullets"]) * (body_sp + 8)

    total_h = hl_h + accent_gap + body_h

    # 수직 위치 (text_valign)
    point_area = 60  # 포인트 라벨 영역 높이
    profile_top = get_profile_top_y()
    bottom_margin = 80  # 프로필과 텍스트 사이 여백
    if text_valign == "top":
        sy = SAFE_TOP + point_area + 30
    elif text_valign == "bottom":
        sy = min(SAFE_BOTTOM - 60 - total_h, profile_top - bottom_margin - total_h)
    else:  # middle
        sy = SAFE_TOP + (SAFE_H - total_h) // 2

    # 헤드라인
    y = wrap_and_draw(
        draw, card.get("headline", ""), PAD, sy, f_hl, hl_sp,
        COLORS["white"], ac_bright, align=text_align,
    )

    # 액센트 라인 (정렬에 따라 위치 변경)
    y += 12
    if text_align == "right":
        draw_accent_line(draw, y, x_start=W - PAD - 80, length=80, color=ac)
    elif text_align == "center":
        draw_accent_line(draw, y, x_start=(W - 80) // 2, length=80, color=ac)
    else:  # left
        draw_accent_line(draw, y, x_start=PAD, length=80, color=ac)
    y += accent_gap - 12

    # 본문 또는 불릿
    if "body" in card:
        y = wrap_and_draw(
            draw, card["body"], PAD, y, f_body, body_sp,
            COLORS["light_gray"], ac_bright, align=text_align,
        )
    elif "bullets" in card:
        for bullet in card["bullets"]:
            clean_b = strip_accent(bullet)
            bw = text_w("• " + clean_b, f_body)
            if text_align == "center":
                bx = W // 2 - bw // 2
            elif text_align == "right":
                bx = W - PAD - bw
            else:  # left
                bx = PAD
            draw.text((bx, y), "•", font=f_body, fill=ac)
            draw_rich_line(draw, bullet, bx + text_w("• ", f_body), y, f_body,
                           COLORS["light_gray"], ac_bright)
            y += body_sp + 8

    return img, y, sy  # y = 텍스트 끝 좌표, sy = 헤드라인 시작 좌표


# ============================================================
# CTA 카드 — 사진 배경
# ============================================================
def render_cta(img, card, fonts):
    draw = ImageDraw.Draw(img)

    # 인스타그램 CTA 변형: 순검정 배경 + 흰색 디바이스 프레임
    cta_image = card.get("cta_image") or os.path.join(os.path.dirname(__file__), "assets", "cta-profile-screen.jpg")
    if cta_image:
        draw.rectangle([(0, 0), (W, H)], fill=(0, 0, 0))
        f_label = fonts.get("category", fonts["source"])
        f_title = fonts.get("summary", fonts["headline"])
        f_body = fonts.get("body", fonts["source"])
        label = card.get("label", "SAVE THE POST").upper()
        lx = W // 2 - text_w(label, f_label) // 2
        draw.text((lx, 78), label, font=f_label, fill=(255, 255, 255))
        title = card.get("title", card.get("summary", ""))
        title_lines = title.split("\n")
        y = 150
        for line in title_lines:
            clean = strip_accent(line)
            if clean:
                x = W // 2 - text_w(clean, f_title) // 2
                draw_rich_line(draw, line, x, y, f_title, (255, 255, 255), COLORS["accent_bright"])
                y += line_h(f_title) + 8
        body = card.get("body", "")
        if body:
            y += 12
            wrap_and_draw(draw, body, PAD, y, f_body, int(line_h(f_body) * 1.35), (255, 255, 255), COLORS["accent_bright"], align="center")

        try:
            src = Image.open(cta_image).convert("RGB")
            fw, fh = 700, 780
            fx, fy = (W - fw) // 2, 420
            draw.rounded_rectangle((fx, fy, fx + fw, fy + fh), radius=58, fill=(9, 10, 13), outline=(45, 48, 54), width=2)
            inner_w, inner_h = fw - 28, fh - 34
            screen = Image.new("RGB", (inner_w, inner_h), (255, 255, 255))
            ratio = min(inner_w / src.width, inner_h / src.height)
            resized = src.resize((int(src.width * ratio), int(src.height * ratio)), Image.LANCZOS)
            sx = (inner_w - resized.width) // 2
            sy = (inner_h - resized.height) // 2
            screen.paste(resized, (sx, sy))
            mask = Image.new("L", (inner_w, inner_h), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w, inner_h), radius=43, fill=255)
            img.paste(screen, (fx + 14, fy + 18), mask)
            draw.rounded_rectangle((fx + fw // 2 - 66, fy + 13, fx + fw // 2 + 66, fy + 41), radius=18, fill=(5, 5, 6))
            # 인스타그램 화면 하단의 CTA 버튼
            by = fy + fh - 68
            bw = (inner_w - 22) // 2
            draw.rounded_rectangle((fx + 14, by, fx + 14 + bw, by + 42), radius=12, fill=COLORS["accent"])
            draw.rounded_rectangle((fx + 24 + bw, by, fx + 24 + bw * 2, by + 42), radius=12, fill=(255, 255, 255), outline=(205, 205, 205), width=2)
            fb = fonts.get("body", fonts["source"])
            follow = "팔로우"
            message = "메시지 보내기"
            draw.text((fx + 14 + (bw - text_w(follow, fb)) // 2, by + 7), follow, font=fb, fill=(255, 255, 255))
            draw.text((fx + 24 + bw + (bw - text_w(message, fb)) // 2, by + 7), message, font=fb, fill=(20, 20, 20))
        except Exception as exc:
            print(f"    CTA 이미지 로드 실패 ({cta_image}): {exc}")
        follow = card.get("follow_text", "Follow →")
        fw_text = fonts.get("handle", fonts["source"])
        fx = W // 2 - text_w(follow, fw_text) // 2
        draw.text((fx, 1288), follow, font=fw_text, fill=(150, 150, 150))
        return img

    f_sum = fonts["summary"]
    f_act = fonts["action"]
    f_src = fonts["source"]

    sum_sp = int(line_h(f_sum) * 1.2)
    src_sp = int(line_h(f_src) * 1.35)

    sum_clean = strip_accent(card.get("summary", ""))
    sum_lines = len(sum_clean.split("\n"))
    sum_h = sum_lines * sum_sp
    act_h = line_h(f_act)
    src_h = line_h(f_src) * 2

    total_h = sum_h + 48 + act_h + 36 + src_h

    # 세이프존 내 수직 중앙
    sy = SAFE_TOP + (SAFE_H - total_h) // 2

    draw_divider(draw, sy - 28)

    y = wrap_and_draw(
        draw, card.get("summary", ""), PAD, sy, f_sum, sum_sp,
        COLORS["white"], COLORS["accent_bright"], align="center",
    )
    y += 48

    draw_divider(draw, y - 16)
    y += 20

    # 액션 텍스트 가운데 정렬
    act_text = card.get("action", "")
    act_x = W // 2 - text_w(act_text, f_act) // 2
    draw.text((act_x, y), act_text, font=f_act, fill=COLORS["accent"])
    y += act_h + 36

    if card.get("source"):
        wrap_and_draw(
            draw, f"출처: {card['source']}", PAD, y, f_src, src_sp,
            COLORS["source_gray"], COLORS["accent_bright"], align="center",
        )

    return img


# ============================================================
# Mono 스타일 — 독백 포맷 (순검정 배경 + 문단)
# ============================================================
MONO_TITLE_X = 76          # 108 - 3% of W (-32)
MONO_TITLE_Y = 870         # 레퍼런스 기준 하단 1/3 라인
MONO_HL_PAD_X = 14         # 줄별 하이라이트 좌우 패딩
MONO_HL_PAD_Y_TOP = 2      # 상단 패딩
MONO_HL_PAD_Y_BOT = 4      # 하단 패딩


def render_mono_cover(img, card, fonts):
    """Mono 커버 — 배경 이미지 위에 줄별 레드 하이라이트 + 흰색 타이틀."""
    title_x = int(card.get("mono_title_x", MONO_TITLE_X))
    title_y = int(card.get("mono_title_y", MONO_TITLE_Y))
    # 상단 오버레이 없음 (원본 밝기 유지) — 하단 그라데이션만 적용
    # 하단 그라데이션 오버레이 (타이틀 주변 ~ 바닥)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(grad)
    grad_start = title_y - 150
    for gy in range(max(0, grad_start), H):
        alpha = min(int((gy - grad_start) / 350 * 200), 200)
        g_draw.line([(0, gy), (W, gy)], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), grad).convert("RGB")
    draw = ImageDraw.Draw(img)

    if card.get("mono_title_size"):
        f_title = load_font(int(card["mono_title_size"]), b"ExtraBold")
    else:
        f_title = fonts["mono_title"]
    title = card.get("title", "")
    lines = [ln for ln in title.split("\n") if ln.strip() != ""]

    lh = line_h(f_title)
    sp = int(lh * 0.98)

    hl_color = COLORS["accent"]
    text_color = (255, 255, 255)

    # 각 줄마다 텍스트 폭만큼 레드 하이라이트 + 흰색 텍스트
    for i, line in enumerate(lines):
        clean = strip_accent(line)
        if not clean:
            continue
        lw = text_w(clean, f_title)
        ly = title_y + i * sp
        # 줄별 레드 하이라이트 (텍스트 근처만)
        draw.rectangle(
            [(title_x - MONO_HL_PAD_X, ly - MONO_HL_PAD_Y_TOP),
             (title_x + lw + MONO_HL_PAD_X, ly + lh + MONO_HL_PAD_Y_BOT)],
            fill=hl_color,
        )
        # 흰색 텍스트
        draw.text((title_x, ly), clean, font=f_title, fill=text_color)

    return img


def render_mono_content(img, card, fonts):
    """Mono 콘텐츠/CTA — 순검정 위에 문단 단위 텍스트."""
    if card.get("side_art") and os.path.exists(card["side_art"]):
        try:
            art = Image.open(card["side_art"]).convert("RGBA")
            art_size = int(card.get("side_art_size", 330))
            art.thumbnail((art_size, art_size), Image.LANCZOS)
            ax = int(card.get("side_art_x", W - PAD - art.width))
            ay = int(card.get("side_art_y", SAFE_TOP + (SAFE_H - art.height) // 2))
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.alpha_composite(art, (ax, ay))
            img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
        except Exception as e:
            print(f"    side_art 로드 실패 ({card['side_art']}): {e}")

    draw = ImageDraw.Draw(img)

    body_weight = card.get("mono_body_weight", "SemiBold").encode("utf-8")
    body_font_path = NOTO_FONT_PATH if card.get("mono_body_font") == "noto" else FONT_PATH
    if card.get("mono_body_size"):
        f_body = load_font(int(card["mono_body_size"]), body_weight, body_font_path)
    else:
        f_body = fonts["mono_body"]
    heading_weight = card.get("mono_heading_weight", "ExtraBold").encode("utf-8")
    f_heading = (
        load_font(int(card["mono_heading_size"]), heading_weight)
        if card.get("mono_heading_size")
        else f_body
    )
    f_caption = fonts["mono_caption"]

    body_sp = int(line_h(f_body) * 1.18)  # 한 문단 내 줄 간격 (레퍼런스 기준)
    heading_sp = int(line_h(f_heading) * 1.12)
    para_gap = int(line_h(f_body) * 0.75)  # 문단 사이 공백 (1줄 크기 이하로 타이트)

    body_text = card.get("body", "")
    # 빈 줄(\n\n)로 문단 분리
    paragraphs = [p for p in re.split(r"\n\s*\n", body_text) if p.strip()]

    source = card.get("source")
    source_sp = int(line_h(f_caption) * 1.35)

    # 전체 높이 계산 (각 문단의 줄 수 × body_sp + 문단 사이 gap)
    max_w = W - 2 * PAD
    total_h = 0
    para_heights = []
    for i, p in enumerate(paragraphs):
        p_font = f_heading if i == 0 else f_body
        p_sp = heading_sp if i == 0 else body_sp
        lines = _count_wrapped_lines(p, p_font, max_w)
        h = lines * p_sp
        para_heights.append(h)
        total_h += h
    total_h += para_gap * max(len(paragraphs) - 1, 0)
    if source:
        total_h += 40 + source_sp  # gap + 1줄 캡션

    # 수직 정렬
    text_valign = card.get("text_valign", "middle")
    profile_top = get_profile_top_y()
    if text_valign == "top":
        sy = SAFE_TOP + 80
    elif text_valign == "bottom":
        sy = profile_top - 60 - total_h
    else:  # middle
        sy = SAFE_TOP + (SAFE_H - total_h) // 2
    sy += int(card.get("text_y_offset", 0))

    text_align = card.get("text_align", "left")
    y = sy
    for i, p in enumerate(paragraphs):
        p_font = f_heading if i == 0 else f_body
        p_sp = heading_sp if i == 0 else body_sp
        y = wrap_and_draw(
            draw, p, PAD, y, p_font, p_sp,
            COLORS["white"], COLORS["accent_bright"],
            align=text_align,
        )
        if i < len(paragraphs) - 1:
            y += para_gap

    if source:
        y += 40
        wrap_and_draw(
            draw, f"출처: {source}", PAD, y, f_caption, source_sp,
            COLORS["source_gray"], COLORS["source_gray"],
            align=text_align,
        )

    return img


def _count_wrapped_lines(text, font, max_w):
    """wrap_and_draw가 실제로 그릴 줄 수 계산 (높이 미리 계산용)."""
    total = 0
    for raw_line in text.split("\n"):
        if not raw_line.strip():
            total += 0.5  # 빈 줄은 절반 높이 (wrap_and_draw 동작과 일치)
            continue
        clean = strip_accent(raw_line)
        if text_w(clean, font) <= max_w:
            total += 1
        else:
            words = clean.split(" ")
            cur = ""
            lines = 0
            for w in words:
                test = f"{cur} {w}".strip() if cur else w
                if text_w(test, font) <= max_w or not cur:
                    cur = test
                else:
                    lines += 1
                    cur = w
            if cur:
                lines += 1
            total += lines
    return max(int(total + 0.99), 1)


# ============================================================
# 카드 렌더링 메인
# ============================================================
def render_card(card, idx, total, fonts, assets):
    card_type = card.get("type", "content")
    photo = assets.get("photos", {}).get(idx)
    style = card.get("style", "glow")

    # ---- Mono 스타일 분기 (독백 포맷) ----
    if style == "mono":
        if card_type == "cover":
            if photo:
                img = photo.copy()  # 원본 사진 그대로 (시프트 없음)
            else:
                img = create_black_bg()
            img = render_mono_cover(img, card, fonts)
            # 커버는 프로필 footer 없이 풀블리드 유지 (레퍼런스 일치)
            return img
        else:
            img = create_black_bg()
            # 상단 사진 슬롯 (photo 필드, 콘텐츠 사진)
            content_photo = assets.get("content_photos", {}).get(idx)
            if content_photo:
                ta = card.get("text_align", "left")
                tv = card.get("text_valign", "middle")
                pp = card.get("photo_position")
                img = place_content_photo(img, content_photo, ta, tv, pp)
            img = render_mono_content(img, card, fonts)
        draw = ImageDraw.Draw(img)
        draw_common(img, draw, idx, total, fonts)
        return img

    # ---- 기존 glow 스타일 ----
    use_rounded = card.get("bg_image") is not None and photo is not None

    if card_type == "cover":
        if use_rounded:
            # bg_image: 둥근 모서리 이미지 + 글로우 배경
            img = create_glow_bg(idx)
            img, _ = place_rounded_photo(img, photo)
        elif photo:
            img = apply_dark_overlay(photo.copy(), opacity=155)
        else:
            img = create_glow_bg(idx)
            streak_y = 300 + (idx * 137) % 500
            img = add_light_streak(img, streak_y, intensity=45)
        icon = assets.get("icons", {}).get(idx)
        img = render_cover(img, card, fonts, icon)
    else:
        if use_rounded:
            # bg_image: 둥근 모서리 이미지 + 글로우 배경
            img = create_glow_bg(idx)
            img, _ = place_rounded_photo(img, photo)
        elif photo:
            img = apply_dark_overlay(photo.copy(), opacity=155)
        else:
            img = create_glow_bg(idx)

        # 콘텐츠 사진 프레임 배치
        content_photo = assets.get("content_photos", {}).get(idx)
        if content_photo:
            if card_type == "content":
                ta = card.get("text_align", "left")
                tv = card.get("text_valign", "middle")
            else:
                ta, tv = "center", "middle"
            pp = card.get("photo_position")
            img = place_content_photo(img, content_photo, ta, tv, pp)

        if card_type == "content" and style != "cta_dark":
            img, text_end_y, headline_start_y = render_content(img, card, fonts)
            text_valign = card.get("text_valign", "middle")
            # 인용 위젯 우선, 그 다음 사진 프레임
            if card.get("quote"):
                img = place_quote_widget(img, card, fonts, text_end_y, text_valign, headline_start_y)
            elif card.get("photo_hint") and not content_photo:
                img = place_placeholder_frame(img, text_end_y, text_valign, headline_start_y)
        elif card_type == "cta" or style == "cta_dark":
            img = render_cta(img, card, fonts)

    # 공통 요소 (최종 이미지 위에)
    draw = ImageDraw.Draw(img)
    draw_common(img, draw, idx, total, fonts)

    return img


# ============================================================
# 메인
# ============================================================
def load_local_image(path):
    """로컬 이미지 파일을 배경 크기로 로드."""
    try:
        img = Image.open(path).convert("RGB")
        # 4:5 비율 크롭 후 리사이즈
        src_w, src_h = img.size
        target_ratio = W / H
        src_ratio = src_w / src_h
        if src_ratio > target_ratio:
            new_w = int(src_h * target_ratio)
            left = (src_w - new_w) // 2
            img = img.crop((left, 0, left + new_w, src_h))
        elif src_ratio < target_ratio:
            new_h = int(src_w / target_ratio)
            top = (src_h - new_h) // 2
            img = img.crop((0, top, src_w, top + new_h))
        return img.resize((W, H), Image.LANCZOS)
    except Exception as e:
        print(f"    로컬 이미지 로드 실패 ({path}): {e}")
        return None


def load_photo_image(path):
    """콘텐츠 사진 프레임용 이미지 로드 (리사이즈 없이)."""
    try:
        return Image.open(path).convert("RGB")
    except Exception as e:
        print(f"    사진 로드 실패 ({path}): {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="카드뉴스 PNG 생성기 (코드 전용)")
    parser.add_argument("--input", required=True, help="카드 데이터 JSON 파일 경로")
    parser.add_argument("--output-dir", help="출력 폴더 (미지정 시 자동 생성)")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 출력 폴더
    if args.output_dir:
        out_dir = args.output_dir
    else:
        today = date.today().isoformat()
        out_dir = os.path.join("output", f"{today}-Cardnews")
        if os.path.exists(out_dir):
            i = 2
            while os.path.exists(f"{out_dir}({i})"):
                i += 1
            out_dir = f"{out_dir}({i})"

    os.makedirs(out_dir, exist_ok=True)

    fonts = load_fonts()
    cards = data["cards"]

    # 에셋 생성
    assets = {"icons": {}, "photos": {}, "content_photos": {}}

    # JSON 파일 기준 상대경로 해석용
    json_dir = os.path.dirname(os.path.abspath(args.input))

    for i, card in enumerate(cards):
        card_type = card.get("type", "content")

        # 콘텐츠 사진 프레임 (photo / photo_hint)
        if card.get("photo"):
            img_path = card["photo"]
            if not os.path.isabs(img_path):
                img_path = os.path.join(json_dir, img_path)
            print(f"콘텐츠 사진 로드 중 (카드 {i + 1}): {img_path}")
            p_img = load_photo_image(img_path)
            if p_img:
                assets["content_photos"][i] = p_img
                print("  → 완료")
            else:
                print("  → 실패")
        elif card.get("photo_hint") and card_type != "cover":
            # photo_hint는 빈 플레이스홀더 프레임으로 렌더링됨
            print(f"빈 프레임 예약 (카드 {i + 1}): {card['photo_hint']}")

        # bg_image 필드: 로컬 이미지를 배경으로 사용
        if card.get("bg_image"):
            img_path = card["bg_image"]
            if not os.path.isabs(img_path):
                img_path = os.path.join(json_dir, img_path)
            print(f"로컬 이미지 로드 중 (카드 {i + 1}): {img_path}")
            local_img = load_local_image(img_path)
            if local_img:
                assets["photos"][i] = local_img
                print("  → 완료")
            else:
                print("  → 실패 (글로우 폴백)")

    # 카드 렌더링
    for i, card in enumerate(cards):
        print(f"카드 {i + 1}/{len(cards)} 렌더링 중...")
        img = render_card(card, i, len(cards), fonts, assets)
        filepath = os.path.join(out_dir, f"{i + 1:02d}.png")
        img.save(filepath, "PNG")
        print(f"  → {filepath}")

    print(f"\n완료! {len(cards)}장의 카드뉴스가 생성되었습니다.")
    print(f"출력 폴더: {out_dir}")


if __name__ == "__main__":
    main()
