"""Tao file PowerPoint (de import vao Canva) tu noi dung docs/THUYET_TRINH.md."""
from __future__ import annotations

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "THUYET_TRINH.pptx")
FIG = os.path.join(ROOT, "results", "figures")

# Mau: xanh dam / cam ( dung voi mau cua thay trong slide )
NAVY = RGBColor(0x12, 0x2A, 0x43)
ORANGE = RGBColor(0xFF, 0x7F, 0x0E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x55, 0x5F, 0x6B)
LIGHT = RGBColor(0xF2, 0xF5, 0xF8)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = 13.333, 7.5
BLANK = prs.slide_layouts[6]


def textbox(slide, x, y, w, h, text, size=18, bold=False, color=NAVY,
            align=PP_ALIGN.LEFT, font="Arial", fill=None, margin=0.08):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    if fill is not None:
        tb.fill.solid()
        tb.fill.fore_color.rgb = fill
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(6)
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.name = font
            r.font.color.rgb = color
    return tb


def header(slide, title, sub=None):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(SW), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    textbox(slide, 0.4, 0.08, 12.5, 0.55, title, 26, True, WHITE)
    if sub:
        textbox(slide, 0.42, 0.63, 12.4, 0.35, sub, 13, False, RGBColor(0xCF, 0xDC, 0xE8))


def footer(slide, n):
    textbox(slide, 0.3, 7.12, 8, 0.3, "XLA 2026 · LAG-Fusion · ĐH Thủy Lợi", 10, False, GRAY)
    textbox(slide, 12.0, 7.12, 1, 0.3, str(n), 10, False, GRAY, PP_ALIGN.RIGHT)


def new(title, sub=None):
    s = prs.slides.add_slide(BLANK)
    header(s, title, sub)
    footer(s, len(prs.slides))
    return s


def add_table(slide, x, y, w, h, data, widths=None, size=13, highlight_last=False):
    rows, cols = len(data), len(data[0])
    t = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
    if widths:
        for j, cw in enumerate(widths):
            t.columns[j].width = Inches(cw)
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(val)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.name = "Arial"
                if i == 0:
                    r.font.bold = True
                    r.font.color.rgb = WHITE
                elif highlight_last and i == rows - 1:
                    r.font.bold = True
                    r.font.color.rgb = NAVY
                else:
                    r.font.color.rgb = NAVY
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
            elif highlight_last and i == rows - 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFF, 0xE6, 0xC4)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
    return t


# ---------- 1. Bia ----------
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(SW), Inches(SH))
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
textbox(s, 1.0, 1.5, 11.3, 1.0, "TĂNG CƯỜNG ẢNH THIẾU SÁNG", 40, True, WHITE)
textbox(s, 1.0, 2.5, 11.3, 0.7, "LAG-Fusion trên bộ dữ liệu LOL-v2-real", 24, False,
        RGBColor(0xFF, 0xB8, 0x66))
textbox(s, 1.0, 3.6, 11.3, 1.4,
        "Cuộc thi Xử lý ảnh 2026 · Đồ án nhóm\nHọc phần Xử lý ảnh số · Trường Đại học Thủy Lợi\nGVHD: TS. Đinh Phú Hùng",
        18, False, WHITE)
textbox(s, 1.0, 5.4, 11.3, 0.6, "100 ảnh test · 600×400 · Seed 42", 15, False,
        RGBColor(0xCF, 0xDC, 0xE8))
textbox(s, 1.0, 6.4, 11.3, 0.5, "Lê Quốc Bảo  ·  Trần Minh Quân  ·  Lê Hoàng Nam", 16, True, WHITE)
footer(s, 1)

# ---------- 2. Nhom da lam gi ----------
s = new("1. NHÓM ĐÃ LÀM GÌ", "Tóm tắt 30 giây")
items = [
    "1  Dò ngược bộ đo: MLI/CI/E/AG trên kênh L của CIELAB — khớp dòng Input của thầy",
    "2  Tái lập công thức z̄ (sai số ≤ 0,0002) → biết đúng ngưỡng cần vượt",
    "3  Đề xuất LAG-Fusion: CLAHE + stretch + bilateral + unsharp + chroma",
    "4  Tối ưu tham số trên tập Train (không dùng test), có phạt corrGrad",
    "5  Đo 100 ảnh test và đối chiếu bảng chuẩn của thầy",
]
y = 1.5
for it in items:
    box = s.shapes.add_shape(1, Inches(0.7), Inches(y), Inches(11.9), Inches(0.92))
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
    textbox(s, 0.9, y + 0.08, 11.5, 0.75, it, 17, False, NAVY)
    y += 1.06

# ---------- 3. Yeu cau de thi ----------
s = new("2. YÊU CẦU CỦA ĐỀ THI", "Slide 'Yêu cầu thực hiện' của thầy")
add_table(s, 0.7, 1.5, 11.9, 5.1, [
    ["Yêu cầu", "Nội dung", "Nhóm làm gì"],
    ["R1 Tra cứu", "Bài báo IEEE/ScienceDirect/Springer", "7 bài, có DOI (Yang 2021, Huang 2013, ...)"],
    ["R2 Hướng", "Retinex · Histogram · Deep · Lai ghép", "Chọn lai ghép & tối ưu hoá"],
    ["R3 Cải tiến", "Không sao chép 100% thuật toán gốc", "Unsharp có khử nhiễu + stretch + chroma"],
    ["R4 AI", "Dùng được nhưng phải hiểu", "Khai báo rõ; mỗi người giải thích 1 phần"],
    ["R5 Nhóm", "Mỗi người 1 việc cụ thể", "N1 lý thuyết · N2 code · N3 thực nghiệm"],
    ["R6 Xếp hạng", "Vượt 4 baseline rồi mới xếp hạng", "Vượt cả 4; hạng 1 trên code nhóm"],
    ["R7 Đánh giá", "4 chỉ số no-reference", "MLI, CI, E, AG + z̄"],
], widths=[2.2, 4.6, 5.1], size=14)

# ---------- 4. Ly thuyet 4 chi so ----------
s = new("3. ĐO BẰNG GÌ? 4 CHỈ SỐ NO-REFERENCE", "Tất cả đo trên kênh L của CIELAB (L ∈ [0,100])")
add_table(s, 0.7, 1.5, 11.9, 3.4, [
    ["Chỉ số", "Ý nghĩa", "Công thức"],
    ["MLI", "Độ sáng trung bình", "μ(L) / 100"],
    ["CI", "Độ tương phản", "σ(L) / 100"],
    ["E", "Lượng thông tin", "−Σ p·log₂p (histogram 256 bin)"],
    ["AG", "Độ sắc nét", "‖∇L‖ trên thang 255, chia 255"],
], widths=[1.6, 3.4, 6.9], size=15)
textbox(s, 0.7, 5.1, 11.9, 1.4,
        "Kiểm chứng: dòng Input của nhóm khớp bảng thầy — 0,0500 / 0,0443 / 4,5533 / 0,0129.\n"
        "z̄ = ¼(z_MLI + z_CI + z_E + z_AG), μ/σ tính trên tập thuật toán so sánh (KHÔNG tính Input).",
        16, False, NAVY)

# ---------- 5. So do thuat toan ----------
s = new("4. THUẬT TOÁN LAG-FUSION", "Cấu hình tối ưu thực thi — trên kênh L")
steps = [
    ("(1) CIELAB", "tách L (sáng), a, b (màu)"),
    ("(2) CLAHE", "clipLimit = 8, tile 2×2"),
    ("(3) Stretch", "kéo giãn phân vị 3% – 97%"),
    ("(4) Bilateral", "khử nhiễu TRƯỚC khi làm nét"),
    ("(5) Unsharp", "L + k(L − Gauss(L)), k = 3, σ = 0,6"),
    ("(6) Chroma", "tăng bão hoà quanh a = b, ×1,15"),
]
y = 1.45
for i, (name, desc) in enumerate(steps):
    c = ORANGE if i in (1, 4) else NAVY
    textbox(s, 0.8, y, 3.0, 0.72, name, 17, True, WHITE, fill=c)
    textbox(s, 3.9, y, 8.5, 0.72, desc, 16, False, NAVY, fill=LIGHT)
    y += 0.83
textbox(s, 0.8, 6.5, 11.9, 0.5,
        "⚠Thiết kế có nhánh gamma/fusion nhưng bộ tối ưu tự tắt (gmix = 0) — không nói quá.",
        13, True, ORANGE)

# ---------- 6. Cai tien ----------
s = new("5. CẢI TIẾN GÌ SO VỚI BẢN GỐC", "R3 — không sao chép 100%")
add_table(s, 0.7, 1.5, 11.9, 4.4, [
    ["Thành phần", "Baseline gốc", "Của nhóm"],
    ["Miền xử lý", "RGB / HSV", "Chỉ kênh L của CIELAB"],
    ["Tương phản", "CLAHE mặc định", "CLAHE tile 2×2 + stretch 3–97%"],
    ["Làm nét", "Không có", "Unsharp + khử nhiễu trước"],
    ["Màu", "Không có", "Tăng chroma quanh trục trung tính"],
    ["Tham số", "Mặc định", "Tối ưu coordinate descent"],
], widths=[2.8, 4.0, 5.1], size=15)
textbox(s, 0.7, 6.1, 11.9, 0.7,
        "Hướng đi: lai ghép & tối ưu hoá (R2) — không dùng học sâu vì cần 689 ảnh GT, dễ overfit.",
        14, False, GRAY)

# ---------- 7. Toi uu ----------
s = new("6. TỐI ƯU THAM SỐ — KHÔNG RÒ RỈ", "Coordinate descent trên 30 ảnh Train")
add_table(s, 0.7, 1.5, 5.8, 4.9, [
    ["Tham số", "Giá trị"],
    ["clip / grid", "8,0 / 2×2"],
    ["us / sig", "3,0 / 0,6"],
    ["pct", "3% – 97%"],
    ["denoise / dsigma", "3 / 30"],
    ["chroma", "1,15"],
    ["gmix", "0 (tắt)"],
], widths=[3.2, 2.6], size=15)
textbox(s, 6.8, 1.5, 5.8, 4.9,
        "Hàm mục tiêu:\nF = z̄_B − λ·max(0, 0,80 − corrGrad)\n\n"
        "GT của tập Train CHỈ dùng để chọn tham số (đo corrGrad), KHÔNG nằm trong thuật toán xử lý ảnh.\n\n"
        "100 ảnh test chỉ dùng để báo cáo lần cuối.",
        15, False, NAVY)

# ---------- 8. Ket qua ----------
s = new("7. KẾT QUẢ CHÍNH", "100 ảnh test · seed 42 · z̄ tính trên 6 phương pháp")
add_table(s, 0.7, 1.45, 11.9, 5.0, [
    ["Phương pháp", "MLI", "CI", "E", "AG", "z̄"],
    ["Input", "0,0500", "0,0443", "4,5533", "0,0129", "—"],
    ["AWF (thầy)", "0,3317", "0,1963", "7,2184", "0,1052", "+0,6845"],
    ["AGCWD", "0,2259", "0,2085", "6,8703", "0,0793", "−0,0186"],
    ["SDD", "0,2425", "0,1192", "6,5764", "0,0240", "−0,7323"],
    ["CLAHE", "0,1948", "0,1273", "6,4399", "0,0647", "−0,7522"],
    ["RRM", "0,2724", "0,0922", "6,2910", "0,0207", "−0,8929"],
    ["LAG-Fusion (nhóm)", "0,3832", "0,3000", "7,5298", "0,1581", "+1,7115"],
], widths=[3.3, 1.7, 1.7, 1.9, 1.7, 1.6], size=14, highlight_last=True)
textbox(s, 0.7, 6.6, 11.9, 0.5,
        "Thắng AWF ở cả 4/4 chỉ số → Hạng A (≥ 8,5) theo quy chế.", 16, True, ORANGE)

# ---------- 9. Doc zbar ----------
s = new("8. ĐỌC z̄ CHO ĐÚNG", "Điểm dễ bị phản biện nhất")
add_table(s, 0.7, 1.5, 11.9, 3.1, [
    ["Quần thể chuẩn hoá", "LAG-Fusion", "AWF", "Dùng để"],
    ["Bảng cố định của thầy (5 pp)", "+2,9372", "+1,4479", "So với ngưỡng 1,45"],
    ["4 baseline + nhóm (không AWF)", "+1,7858", "—", "Xếp hạng nội bộ"],
    ["6 pp: 5 pp thầy + nhóm", "+1,7115", "+0,6845", "So sánh công bằng nhất"],
], widths=[5.0, 2.2, 2.0, 2.7], size=14)
textbox(s, 0.7, 4.9, 11.9, 1.8,
        "⚠ +1,7858 KHÔNG so trực tiếp với +1,4479 (khác quần thể chuẩn hoá).\n"
        "Kể cả khi thầy chạy lại code nhóm: LAG-Fusion hạng 1 (+1,9274) trước SDD, CLAHE, AGCWD, RRM.",
        16, False, NAVY)

# ---------- 10. Anh so sanh ----------
s = new("9. ẢNH SO SÁNH TRỰC QUAN", "LOL-v2-real · ảnh index 3, 25, 60, 88")
img = os.path.join(FIG, "visual_grid.png")
if os.path.exists(img):
    s.shapes.add_picture(img, Inches(3.2), Inches(1.25), height=Inches(5.5))
else:
    textbox(s, 1, 3, 11, 1, "Thiếu results/figures/visual_grid.png", 18, True, ORANGE)
textbox(s, 0.5, 7.0, 12.3, 0.4,
        "Input → CLAHE → AGCWD → RRM → LAG-Fusion → GT (từ trên xuống)", 11, False, GRAY,
        PP_ALIGN.CENTER)

# ---------- 11. Bang bieu do ----------
s = new("10. BIỂU ĐỒ BỔ TRỢ", "Có sẵn trong results/figures/")
for i, (name, caption) in enumerate([
    ("zbar_bar.png", "Xếp hạng z̄ (Hình 2 của thầy)"),
    ("metrics_box.png", "Hộp 4 chỉ số"),
    ("radar.png", "Radar 4 chỉ số"),
    ("scatter_mli_ag.png", "Đánh đổi sáng ↔ sắc nét"),
]):
    p = os.path.join(FIG, name)
    x = 0.7 + (i % 2) * 6.2
    y = 1.4 + (i // 2) * 2.9
    if os.path.exists(p):
        s.shapes.add_picture(p, Inches(x + 0.6), Inches(y), height=Inches(2.3))
    textbox(s, x, y + 2.4, 5.8, 0.4, caption, 12, True, NAVY, PP_ALIGN.CENTER)

# ---------- 12. Kiem chung nhieu ----------
s = new("11. AG CAO CÓ PHẢI NHIỄU?", "Kiểm chứng trung thực")
add_table(s, 0.7, 1.5, 11.9, 3.4, [
    ["Phương pháp", "PSNR", "σ nhiễu", "AG vùng cạnh", "corrGrad"],
    ["Input", "9,72", "2,42", "0,0368", "0,818"],
    ["CLAHE", "11,66", "6,42", "0,0818", "0,846"],
    ["RRM", "11,85", "2,56", "0,0282", "0,698"],
    ["LAG-Fusion", "14,00", "24,87", "0,4053", "0,782"],
], widths=[3.1, 2.0, 2.0, 2.8, 2.0], size=14, highlight_last=True)
textbox(s, 0.7, 5.2, 11.9, 1.6,
        "AG vùng cạnh cao nhất (0,4053) → tăng chủ yếu ở cấu trúc thật.\n"
        "Nhưng σ nhiễu cao hơn CLAHE và corrGrad thấp hơn CLAHE → nhóm KHÔNG khẳng định 'không có nhiễu'.\n"
        "PSNR cao nhất là SDD (14,29 dB), LAG-Fusion 14,00 dB.",
        15, False, NAVY)

# ---------- 13. Phan bien ----------
s = new("12. CÂU HỎI PHẢN BIỆN", "Chuẩn bị cho phần thầy hỏi")
add_table(s, 0.7, 1.45, 11.9, 5.4, [
    ["Câu hỏi", "Trả lời ngắn"],
    ["Vì sao no-reference?", "Đề quy định; thêm PSNR/SSIM để kiểm chứng"],
    ["z̄ tính thế nào?", "μ/σ trên tập thuật toán, không tính Input"],
    ["+1,7858 so +1,4479?", "Khác quần thể; so công bằng +1,7115 vs +0,6845"],
    ["Có rò rỉ test?", "Không: tối ưu trên Train, test chỉ báo cáo"],
    ["gmix = 0 còn fusion?", "Bản tối ưu fusion không chạy — nói đúng"],
    ["Nếu thầy chạy code?", "LAG-Fusion hạng 1 (+1,9274)"],
    ["Dùng AI?", "Có, được phép; nhóm hiểu và tự trình bày"],
], widths=[4.6, 7.3], size=14)

# ---------- 14. Ket luan ----------
s = new("13. KẾT LUẬN", "Điểm mạnh và điểm yếu")
textbox(s, 0.8, 1.45, 5.7, 0.6, "ĐIỂM MẠNH", 20, True, RGBColor(0x1B, 0x7A, 0x3D))
textbox(s, 0.8, 2.1, 5.7, 3.6,
        "• Bộ đo khớp bảng thầy\n• Tái lập z̄ sai số ≤ 0,0002\n• Vượt AWF 4/4 chỉ số\n• Hạng 1 cả bảng thầy lẫn code nhóm\n• Tối ưu có phạt corrGrad\n• Có kiểm tra nhiễu trực quan",
        16, False, NAVY)
textbox(s, 6.9, 1.45, 5.7, 0.6, "ĐIỂM YẾU (trung thực)", 20, True, ORANGE)
textbox(s, 6.9, 2.1, 5.7, 3.6,
        "• corrGrad 0,782 < CLAHE 0,846\n• σ nhiễu 24,87 > CLAHE 6,42\n• SSIM 0,433 < CLAHE 0,442\n• PSNR 14,00 < SDD 14,29\n• Nhánh gamma/fusion bị tắt",
        16, False, NAVY)
textbox(s, 0.8, 6.1, 11.8, 0.8,
        "Kết luận: Đạt Hạng A (≥ 8,5) theo quy chế — vượt AWF và cả 4 baseline.",
        19, True, WHITE, PP_ALIGN.CENTER, fill=NAVY)

prs.save(OUT)
print("Da luu:", OUT, "|", len(prs.slides), "slides")
