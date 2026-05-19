# -*- coding: utf-8 -*-
"""
Veri Madenciliği Projesi - PowerPoint Sunum Oluşturucu
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ── Renk Paleti ──
BG_DARK = RGBColor(0x0F, 0x17, 0x2A)       # Koyu lacivert arka plan
BG_CARD = RGBColor(0x1A, 0x25, 0x3C)       # Kart arka planı
ACCENT  = RGBColor(0x38, 0xBD, 0xF8)       # Açık mavi vurgu
ACCENT2 = RGBColor(0xA7, 0x8B, 0xFA)       # Mor vurgu
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
GRAY    = RGBColor(0x94, 0xA3, 0xB8)
LIGHT   = RGBColor(0xE2, 0xE8, 0xF0)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
W = prs.slide_width
H = prs.slide_height

def add_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape(slide, left, top, width, height, color, radius=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    if radius:
        shape.adjustments[0] = radius
    return shape

def add_text(slide, left, top, width, height, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_accent_line(slide, left, top, width=Inches(1.2)):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(4))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()
    return shape

def add_bullet_list(slide, left, top, width, height, items, size=16, color=LIGHT):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = Pt(8)
        p.level = 0
    return txBox

IMG_DIR = os.path.dirname(os.path.abspath(__file__))

# ═══════════════════════════════════════════════════════════
# SLIDE 1 - KAPAK
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
# Dekoratif şerit
add_shape(slide, Inches(0), Inches(0), Inches(0.15), H, ACCENT)
# Başlık
add_text(slide, Inches(1.5), Inches(1.8), Inches(10), Inches(1.2),
         "Steam Indie Oyunlarında", size=28, color=GRAY, bold=False)
add_text(slide, Inches(1.5), Inches(2.5), Inches(10), Inches(1.5),
         "Başarı Faktörlerinin Veri Madenciliği\nile Keşfedilmesi", size=42, color=WHITE, bold=True)
add_accent_line(slide, Inches(1.5), Inches(4.3), Inches(2))
add_text(slide, Inches(1.5), Inches(4.8), Inches(10), Inches(0.6),
         "Hibrit Makine Öğrenmesi Yaklaşımı  •  K-Means + XGBoost", size=18, color=ACCENT)
add_text(slide, Inches(1.5), Inches(5.6), Inches(10), Inches(0.5),
         "Emre  |  2026", size=16, color=GRAY)

# ═══════════════════════════════════════════════════════════
# SLIDE 2 - PROJE ÖZETİ
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(6), Inches(0.7),
         "Proje Özeti", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

items = [
    "🎯  Amaç: Steam platformundaki indie oyunların başarı faktörlerini belirlemek",
    "📊  Veri Kaynağı: SteamSpy API — 52.781 indie oyun verisi",
    "🔧  Özellikler: 66 sütun (fiyat, inceleme, CCU, sahiplik, etiketler, türler vb.)",
    "🤖  Yöntem: Hibrit ML — Denetimsiz (K-Means) + Denetimli (XGBoost)",
    "🎓  Hedef: Oyun kümelerini keşfetmek ve bu kümeleri tahmin edebilmek",
]
add_bullet_list(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(5), items, size=20)

# ═══════════════════════════════════════════════════════════
# SLIDE 3 - VERİ TOPLAMA
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(6), Inches(0.7),
         "Veri Toplama & Ön İşleme", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

# Sol kart
card1 = add_shape(slide, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2), BG_CARD, 0.02)
add_text(slide, Inches(1.2), Inches(1.8), Inches(5), Inches(0.5),
         "Veri Kaynağı", size=22, color=ACCENT, bold=True)
items1 = [
    "• SteamSpy Tag API → Toplu veri (tek istek)",
    "• SteamSpy AppDetails → Detaylı bilgi",
    "• Steam Store API → Platform, başarım, DLC",
    "• 52.781 oyun, 66 özellik",
    "• Rate limiting: 1-1.5 sn/istek",
    "• Checkpoint sistemi ile güvenli toplama",
]
add_bullet_list(slide, Inches(1.2), Inches(2.4), Inches(4.8), Inches(4), items1, size=16)

# Sağ kart
card2 = add_shape(slide, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2), BG_CARD, 0.02)
add_text(slide, Inches(7.2), Inches(1.8), Inches(5), Inches(0.5),
         "Ön İşleme Adımları", size=22, color=ACCENT2, bold=True)
items2 = [
    "• Eksik değerler: name, developer → 'Unknown'",
    "• owners aralığı → ortalama sayısal değer",
    "• Fiyat: cent → dolar dönüşümü",
    "• positive_ratio hesaplama",
    "• IQR ile aykırı değer tespiti",
    "  → CCU: 9.849 aykırı, Fiyat: 1.328 aykırı",
]
add_bullet_list(slide, Inches(7.2), Inches(2.4), Inches(4.8), Inches(4), items2, size=16)

# ═══════════════════════════════════════════════════════════
# SLIDE 4 - ÖZELLİK MÜHENDİSLİĞİ
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(8), Inches(0.7),
         "Özellik Mühendisliği (Feature Engineering)", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

cols_data = [
    ("Ham Metrikler", ACCENT, [
        "price, initialprice, discount",
        "positive, negative, ccu",
        "owners, userscore",
        "average_forever, median_forever",
    ]),
    ("Türetilen Özellikler", ACCENT2, [
        "average_owners, total_reviews",
        "positive_ratio, reviews_per_owner",
        "ccu_per_owner, is_free",
        "playtime_recency_ratio",
    ]),
    ("Etiket & Tür Özellikleri", RGBColor(0x4A, 0xDE, 0x80), [
        "tag_2d, tag_3d, tag_puzzle...",
        "genre_action, genre_rpg...",
        "tag_singleplayer, tag_multiplayer",
        "Toplam 30+ binary özellik",
    ]),
]
for i, (title, color, items) in enumerate(cols_data):
    x = Inches(0.8 + i * 4.1)
    card = add_shape(slide, x, Inches(1.6), Inches(3.7), Inches(4.8), BG_CARD, 0.02)
    add_text(slide, x + Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.5),
             title, size=20, color=color, bold=True)
    add_bullet_list(slide, x + Inches(0.3), Inches(2.5), Inches(3.2), Inches(3.5),
                    [f"• {it}" for it in items], size=15, color=LIGHT)

# ═══════════════════════════════════════════════════════════
# SLIDE 5 - K-MEANS KÜMELEME
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(8), Inches(0.7),
         "Faz 1: Denetimsiz Öğrenme — K-Means Kümeleme", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

# Elbow + Silhouette grafiği
img_path = os.path.join(IMG_DIR, "elbow_silhouette.png")
if os.path.exists(img_path):
    slide.shapes.add_picture(img_path, Inches(0.6), Inches(1.5), Inches(7.5), Inches(3))

# Sağ taraf bilgi kartı
card = add_shape(slide, Inches(8.5), Inches(1.5), Inches(4.2), Inches(5.3), BG_CARD, 0.02)
add_text(slide, Inches(8.9), Inches(1.7), Inches(3.5), Inches(0.5),
         "Kümeleme Sonuçları", size=22, color=ACCENT, bold=True)
items = [
    "• Optimal k = 2 (Elbow + Silhouette)",
    "• Silhouette Skoru: ~0.063",
    "• Küme 0: ~20.800 oyun",
    "• Küme 1: ~32.000 oyun",
    "• Özellikler: price, ccu,",
    "  positive_ratio, average_owners",
    "• StandardScaler + SimpleImputer",
]
add_bullet_list(slide, Inches(8.9), Inches(2.3), Inches(3.5), Inches(4), items, size=15)

# Küme dağılımı grafiği
img_path2 = os.path.join(IMG_DIR, "cluster_distribution.png")
if os.path.exists(img_path2):
    slide.shapes.add_picture(img_path2, Inches(0.6), Inches(4.7), Inches(7.5), Inches(2.5))

# ═══════════════════════════════════════════════════════════
# SLIDE 6 - XGBOOST (İlk Model)
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
         "Faz 2: Denetimli Öğrenme — XGBoost Sınıflandırma", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

# Confusion Matrix
img_cm = os.path.join(IMG_DIR, "confusion_matrix.png")
if os.path.exists(img_cm):
    slide.shapes.add_picture(img_cm, Inches(0.6), Inches(1.5), Inches(4.5), Inches(4.5))

# Feature Importance
img_fi = os.path.join(IMG_DIR, "feature_importance.png")
if os.path.exists(img_fi):
    slide.shapes.add_picture(img_fi, Inches(5.3), Inches(1.5), Inches(5), Inches(3.2))

# Sonuç kartı
card = add_shape(slide, Inches(5.3), Inches(5), Inches(7.2), Inches(2), BG_CARD, 0.02)
add_text(slide, Inches(5.7), Inches(5.1), Inches(6.5), Inches(0.4),
         "İlk Model Sonuçları (6 özellik)", size=18, color=ACCENT, bold=True)
items = [
    "Accuracy: %99.95  |  F1: 0.91  |  En önemli: average_owners, negative, positive"
]
add_bullet_list(slide, Inches(5.7), Inches(5.6), Inches(6.5), Inches(1.2), items, size=15)

# ═══════════════════════════════════════════════════════════
# SLIDE 7 - REGULARIZED XGBOOST
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
         "Düzenlileştirilmiş XGBoost (54 Özellik)", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

# Regularized Confusion Matrix
img_cmr = os.path.join(IMG_DIR, "confusion_matrix_regularized.png")
if os.path.exists(img_cmr):
    slide.shapes.add_picture(img_cmr, Inches(0.6), Inches(1.5), Inches(4.5), Inches(4.5))

# Regularized Feature Importance
img_fir = os.path.join(IMG_DIR, "feature_importance_regularized.png")
if os.path.exists(img_fir):
    slide.shapes.add_picture(img_fir, Inches(5.3), Inches(1.5), Inches(7), Inches(3.2))

# Sonuç kartı
card = add_shape(slide, Inches(5.3), Inches(5), Inches(7.2), Inches(2), BG_CARD, 0.02)
add_text(slide, Inches(5.7), Inches(5.1), Inches(6.5), Inches(0.4),
         "Düzenlileştirilmiş Model (L1 + L2)", size=18, color=ACCENT2, bold=True)
items = [
    "Accuracy: %95.72  |  54 özellik  |  Overfitting azaltıldı",
    "En önemli: tag_2d, is_discounted, price_discount_pct"
]
add_bullet_list(slide, Inches(5.7), Inches(5.6), Inches(6.5), Inches(1.2), items, size=15)

# ═══════════════════════════════════════════════════════════
# SLIDE 8 - CROSS VALIDATION
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
         "Çapraz Doğrulama & Model Güvenilirliği", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

img_cv = os.path.join(IMG_DIR, "cross_validation_results.png")
if os.path.exists(img_cv):
    slide.shapes.add_picture(img_cv, Inches(0.8), Inches(1.5), Inches(8), Inches(3.5))

card = add_shape(slide, Inches(9.2), Inches(1.5), Inches(3.5), Inches(5.3), BG_CARD, 0.02)
add_text(slide, Inches(9.5), Inches(1.7), Inches(3), Inches(0.5),
         "5-Fold CV Sonuçları", size=20, color=ACCENT, bold=True)
items = [
    "• Ortalama Accuracy: %95.34",
    "• Train ≈ CV Test skoru",
    "• Overfitting yok",
    "• F1 (macro) tutarlı",
    "• F1 (weighted) tutarlı",
    "• Model genellenebilir",
]
add_bullet_list(slide, Inches(9.5), Inches(2.3), Inches(3), Inches(4), items, size=15)

# ═══════════════════════════════════════════════════════════
# SLIDE 9 - METODOLOJI ÖZETİ
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(8), Inches(0.7),
         "Metodoloji Akışı", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

steps = [
    ("1", "Veri Toplama", "SteamSpy API\n52.781 oyun", ACCENT),
    ("2", "Ön İşleme", "Temizleme\nÖzellik Müh.", ACCENT2),
    ("3", "K-Means", "Kümeleme\nk=2 segment", RGBColor(0x4A, 0xDE, 0x80)),
    ("4", "XGBoost", "Sınıflandırma\n%95+ accuracy", RGBColor(0xFB, 0xBF, 0x24)),
    ("5", "Doğrulama", "5-Fold CV\nGeneralize", RGBColor(0xF4, 0x72, 0xB6)),
]
for i, (num, title, desc, color) in enumerate(steps):
    x = Inches(0.6 + i * 2.5)
    y = Inches(2.2)
    # Daire numarası
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.7), y, Inches(0.8), Inches(0.8))
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    tf = circle.text_frame
    tf.paragraphs[0].text = num
    tf.paragraphs[0].font.size = Pt(24)
    tf.paragraphs[0].font.color.rgb = BG_DARK
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.word_wrap = False
    # Ok (son adım hariç)
    if i < len(steps) - 1:
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(1.8), y + Inches(0.2), Inches(0.6), Inches(0.4))
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = GRAY
        arrow.line.fill.background()
    # Başlık ve açıklama
    add_text(slide, x, y + Inches(1.1), Inches(2.2), Inches(0.4),
             title, size=18, color=color, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x, y + Inches(1.6), Inches(2.2), Inches(1),
             desc, size=14, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════
# SLIDE 10 - SONUÇLAR VE ÇIKARIMLAR
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(8), Inches(0.7),
         "Sonuçlar & Çıkarımlar", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

findings = [
    ("📈", "Sahiplik & İncelemeler", "average_owners ve review sayıları başarı segmentini belirleyen en güçlü faktörler."),
    ("🏷️", "Etiketler Önemli", "tag_2d, is_discounted gibi oyun özellikleri düzenlileştirilmiş modelde öne çıktı."),
    ("💰", "Fiyat Etkisi", "Fiyat tek başına düşük önemde; ancak indirim durumu ve indirim yüzdesi etkili."),
    ("🎮", "İki Segment", "K-Means ile oyunlar 2 doğal kümeye ayrıldı — düşük ve yüksek etkileşimli."),
]
for i, (icon, title, desc) in enumerate(findings):
    x = Inches(0.8 + (i % 2) * 6.2)
    y = Inches(1.6 + (i // 2) * 2.8)
    card = add_shape(slide, x, y, Inches(5.8), Inches(2.4), BG_CARD, 0.02)
    add_text(slide, x + Inches(0.3), y + Inches(0.2), Inches(0.6), Inches(0.6),
             icon, size=28, color=WHITE)
    add_text(slide, x + Inches(1), y + Inches(0.3), Inches(4.5), Inches(0.5),
             title, size=20, color=ACCENT, bold=True)
    add_text(slide, x + Inches(1), y + Inches(0.9), Inches(4.5), Inches(1.2),
             desc, size=15, color=LIGHT)

# ═══════════════════════════════════════════════════════════
# SLIDE 11 - TEKNOLOJİLER
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, Inches(0.8), Inches(0.5), Inches(8), Inches(0.7),
         "Kullanılan Teknolojiler & Araçlar", size=32, color=WHITE, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.1))

techs = [
    ("Python 3.12", "Ana programlama dili"),
    ("Pandas & NumPy", "Veri manipülasyonu"),
    ("Scikit-learn", "K-Means, StandardScaler, metrikler"),
    ("XGBoost", "Gradient boosting sınıflandırma"),
    ("Matplotlib & Seaborn", "Veri görselleştirme"),
    ("SteamSpy API", "Veri kaynağı"),
    ("Steam Store API", "Zenginleştirme verisi"),
    ("Jupyter Notebook", "Geliştirme ortamı"),
]
for i, (name, desc) in enumerate(techs):
    col = i % 4
    row = i // 4
    x = Inches(0.6 + col * 3.15)
    y = Inches(1.8 + row * 2.5)
    card = add_shape(slide, x, y, Inches(2.9), Inches(2), BG_CARD, 0.02)
    add_text(slide, x + Inches(0.3), y + Inches(0.4), Inches(2.4), Inches(0.5),
             name, size=18, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + Inches(0.3), y + Inches(1), Inches(2.4), Inches(0.7),
             desc, size=14, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════
# SLIDE 12 - KAPANIŞ
# ═══════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_shape(slide, Inches(0), Inches(0), Inches(0.15), H, ACCENT)
add_text(slide, Inches(1.5), Inches(2.5), Inches(10), Inches(1),
         "Teşekkürler", size=48, color=WHITE, bold=True)
add_accent_line(slide, Inches(1.5), Inches(3.5), Inches(2))
add_text(slide, Inches(1.5), Inches(4), Inches(10), Inches(0.8),
         "Sorularınız İçin Hazırım", size=24, color=ACCENT)
add_text(slide, Inches(1.5), Inches(5.5), Inches(10), Inches(0.5),
         "Veri Madenciliği Projesi  •  2026", size=16, color=GRAY)

# ── Kaydet ──
output_path = os.path.join(IMG_DIR, "Veri_Madenciligi_Sunum.pptx")
prs.save(output_path)
print(f"Sunum başarıyla oluşturuldu: {output_path}")
