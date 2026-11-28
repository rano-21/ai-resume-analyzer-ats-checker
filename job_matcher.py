import io
import re
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont


def _clean_markdown_line(line):
    cleaned = line.strip()
    # Convert markdown headings like "## Skills" -> "SKILLS"
    heading_match = re.match(r"^#{1,6}\s+(.*)$", cleaned)
    if heading_match:
        return ("HEADING", heading_match.group(1).strip())

    # Convert bullet markers (* or -) to clean bullet symbol
    bullet_match = re.match(r"^[-*+]\s+(.*)$", cleaned)
    is_bullet = False
    if bullet_match:
        is_bullet = True
        cleaned = bullet_match.group(1).strip()

    # Remove bold/italic/code markdown markers
    cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\*(.*?)\*", r"\1", cleaned)
    cleaned = re.sub(r"`(.*?)`", r"\1", cleaned)
    # Replace non-latin typography characters that core PDF fonts don't support
    cleaned = cleaned.replace("—", "-").replace("–", "-").replace("•", "-")
    cleaned = cleaned.encode("latin-1", errors="replace").decode("latin-1")

    return ("BULLET" if is_bullet else "TEXT", cleaned)


def markdown_to_pdf_bytes(markdown_text):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_margins(15, 15, 15)

    for raw_line in markdown_text.splitlines():
        kind, text = _clean_markdown_line(raw_line)

        if not text:
            pdf.ln(3)
            continue

        if kind == "HEADING":
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(0, 6, text.upper())
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(2)
        elif kind == "BULLET":
            pdf.set_font("Helvetica", "", 10)
            pdf.set_x(18)
            pdf.multi_cell(0, 5, f"- {text}")
        else:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_x(15)
            pdf.multi_cell(0, 5, text)

    output = pdf.output()
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    return output.encode("latin-1")


def _load_font(size, bold=False):
    font_candidates = (
        [
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\calibrib.ttf",
            "C:\\Windows\\Fonts\\segoeui.ttf",
        ]
        if bold
        else [
            "C:\\Windows\\Fonts\\arial.ttf",
            "C:\\Windows\\Fonts\\calibri.ttf",
            "C:\\Windows\\Fonts\\segoeui.ttf",
        ]
    )
    for path in font_candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def markdown_to_png_bytes(markdown_text):
    width = 1240
    margin_x = 70
    margin_y = 70
    max_text_width = width - (margin_x * 2)

    heading_font = _load_font(26, bold=True)
    body_font = _load_font(18, bold=False)
    bold_body_font = _load_font(18, bold=True)

    # First pass: wrap lines to calculate exact page height
    wrapped_lines = []
    temp_img = Image.new("RGB", (width, 100), "white")
    temp_draw = ImageDraw.Draw(temp_img)

    for raw_line in markdown_text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            wrapped_lines.append(("SPACE", "", 14))
            continue

        heading_match = re.match(r"^#{1,6}\s+(.*)$", stripped)
        if heading_match:
            clean_h = re.sub(r"[*_`]", "", heading_match.group(1)).strip().upper()
            wrapped_lines.append(("SPACE", "", 12))
            wrapped_lines.append(("HEADING", clean_h, 36))
            wrapped_lines.append(("DIVIDER", "", 14))
            continue

        bullet_match = re.match(r"^[-*+]\s+(.*)$", stripped)
        is_bullet = bool(bullet_match)
        content = bullet_match.group(1).strip() if bullet_match else stripped
        content = re.sub(r"\*\*(.*?)\*\*", r"\1", content)
        content = re.sub(r"\*(.*?)\*", r"\1", content)
        content = re.sub(r"`(.*?)`", r"\1", content)

        prefix = "• " if is_bullet else ""
        words = (prefix + content).split()
        current_line = ""
        font_to_use = bold_body_font if (len(content) < 60 and ":" in content and not is_bullet) else body_font

        for word in words:
            candidate = f"{current_line} {word}".strip()
            bbox = temp_draw.textbbox((0, 0), candidate, font=font_to_use)
            if (bbox[2] - bbox[0]) <= max_text_width:
                current_line = candidate
            else:
                if current_line:
                    wrapped_lines.append(("BODY", current_line, 26, font_to_use))
                current_line = word

        if current_line:
            wrapped_lines.append(("BODY", current_line, 26, font_to_use))

    total_height = margin_y * 2 + sum(item[2] for item in wrapped_lines) + 40
    total_height = max(total_height, 1400)

    img = Image.new("RGB", (width, total_height), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    y = margin_y
    for item in wrapped_lines:
        kind = item[0]
        if kind == "SPACE":
            y += item[2]
        elif kind == "HEADING":
            draw.text((margin_x, y), item[1], fill="#111827", font=heading_font)
            y += item[2]
        elif kind == "DIVIDER":
            draw.line([(margin_x, y), (width - margin_x, y)], fill="#CBD5E1", width=2)
            y += item[2]
        elif kind == "BODY":
            draw.text((margin_x, y), item[1], fill="#1F2937", font=item[3])
            y += item[2]

    # Crop nicely to actual content height with bottom padding
    cropped = img.crop((0, 0, width, min(total_height, y + margin_y)))
    buf = io.BytesIO()
    cropped.save(buf, format="PNG")
    return buf.getvalue()