# -*- coding: utf-8 -*-
"""
Компоновка реальных скриншотов работающего приложения Seifullin Campus (Chrome headless)
в отчётные иллюстрации 300 DPI:
  - /diagrams/output/fig5_app_screens.png  (4 экрана мобильного PWA 390×844)
  - /diagrams/output/fig6_admin_panel.png  (Веб-кабинет оператора ЦОС /admin)
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "output"
RAW_DIR = OUT_DIR / "_raw_screenshots"


def get_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/DejaVuSans-Bold.ttf" if bold else "C:/Windows/Fonts/DejaVuSans.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def auto_crop_phone(img: Image.Image) -> Image.Image:
    """Обрезает верхнюю системную панель оболочки и поля вокруг рамки смартфона."""
    w, h = img.size
    # Находим пиксели тёмной рамки смартфона (border-slate-900 ~ #0f172a), начиная строго ниже шапки AppShell
    px = img.load()
    min_x, max_x = w, 0
    min_y, max_y = h, 0
    y_start = int(h * 0.105)
    for y in range(y_start, int(h * 0.99)):
        for x in range(int(w * 0.02), int(w * 0.98)):
            r, g, b = px[x, y][:3]
            if r < 30 and g < 35 and b < 55:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
    if max_x - min_x > w * 0.4 and max_y - min_y > h * 0.5:
        pad = 4
        return img.crop((
            max(0, min_x - pad),
            max(y_start, min_y - pad),
            min(w, max_x + pad),
            min(h, max_y + pad),
        ))
    return img.crop((int(w * 0.04), int(h * 0.11), int(w * 0.96), int(h * 0.97)))


def compose_mobile_grid() -> Path:
    items = [
        ("screen_schedule.png", "а) Расписание и офлайн-кэш"),
        ("screen_notifications.png", "б) Центр Push-уведомлений"),
        ("screen_map.png", "в) Карта кампуса и маршрут"),
        ("screen_cos.png", "г) Электронные обращения (ЦОС)"),
    ]
    cropped = []
    for fname, caption in items:
        im = Image.open(RAW_DIR / fname).convert("RGB")
        cropped.append((auto_crop_phone(im), caption))

    target_h = 1380
    resized = []
    for im, caption in cropped:
        ratio = target_h / im.height
        nw = int(im.width * ratio)
        resized.append((im.resize((nw, target_h), Image.Resampling.LANCZOS), caption))

    gap = 48
    margin_x = 48
    top_pad = 95
    bottom_pad = 85
    total_w = margin_x * 2 + sum(im.width for im, _ in resized) + gap * (len(resized) - 1)
    total_h = top_pad + target_h + bottom_pad

    canvas = Image.new("RGB", (total_w, total_h), "white")
    draw = ImageDraw.Draw(canvas)

    title_font = get_font(42, bold=True)
    cap_font = get_font(28, bold=True)

    title = "Экранные формы мобильного прототипа «Seifullin Campus» (режим 390×844)"
    bbox = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((total_w - (bbox[2] - bbox[0])) // 2, 26), title, fill="#0F2D52", font=title_font)

    cur_x = margin_x
    for im, caption in resized:
        canvas.paste(im, (cur_x, top_pad))
        cb = draw.textbbox((0, 0), caption, font=cap_font)
        cx = cur_x + (im.width - (cb[2] - cb[0])) // 2
        draw.text((cx, top_pad + target_h + 22), caption, fill="#1E293B", font=cap_font)
        cur_x += im.width + gap

    out_path = OUT_DIR / "fig5_app_screens.png"
    canvas.save(out_path, dpi=(300, 300))
    print(f"[PNG] Composed {out_path} ({canvas.size})")
    return out_path


def compose_admin_figure() -> Path:
    im = Image.open(RAW_DIR / "screen_admin.png").convert("RGB")
    w, h = im.size
    # Отсекаем нижний пустой отступ, если есть, сохраняя верхнюю шапку и дашборд ЦОС
    crop_im = im.crop((0, 0, w, min(h, int(w * 0.60))))

    pad_x = 36
    top_pad = 78
    bot_pad = 28
    cw = crop_im.width + pad_x * 2
    ch = crop_im.height + top_pad + bot_pad
    canvas = Image.new("RGB", (cw, ch), "white")
    draw = ImageDraw.Draw(canvas)

    title_font = get_font(36, bold=True)
    title = "Веб-кабинет оператора ЦОС и центр отправки Push-уведомлений (/admin)"
    bbox = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((cw - (bbox[2] - bbox[0])) // 2, 20), title, fill="#0F2D52", font=title_font)

    canvas.paste(crop_im, (pad_x, top_pad))
    # Тонкая деловая рамка вокруг скриншота
    draw.rectangle(
        [pad_x - 1, top_pad - 1, pad_x + crop_im.width, top_pad + crop_im.height],
        outline="#CBD5E1",
        width=2,
    )

    out_path = OUT_DIR / "fig6_admin_panel.png"
    canvas.save(out_path, dpi=(300, 300))
    print(f"[PNG] Composed {out_path} ({canvas.size})")
    return out_path


if __name__ == "__main__":
    compose_mobile_grid()
    compose_admin_figure()
