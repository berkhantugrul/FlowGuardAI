"""
Bilingual (English + Natural Turkish) Academic Presentation Generator (.pptx)
Written in clear Computer Science & Artificial Intelligence style (minimal security jargon):
  - docs/FlowGuard_AI_Academic_Presentation.pptx (English, 16 slides)
  - docs/FlowGuard_AI_Akademik_Sunum_TR.pptx (Turkish, 16 slides)
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_ROOT = os.path.join(BASE_DIR, "docs", "figures")

C_NAVY = RGBColor(15, 23, 42)
C_NAVY_MID = RGBColor(30, 41, 59)
C_BLUE = RGBColor(29, 78, 216)
C_SKY = RGBColor(56, 189, 248)
C_TEAL = RGBColor(13, 148, 136)
C_PURPLE = RGBColor(124, 58, 237)
C_PINK = RGBColor(219, 39, 119)
C_AMBER = RGBColor(217, 119, 6)
C_CORAL = RGBColor(220, 38, 38)
C_BG = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)
C_BORDER = RGBColor(226, 232, 240)
C_TEXT = RGBColor(30, 41, 59)
C_MUTED = RGBColor(100, 116, 139)
C_SOFT_BLUE = RGBColor(239, 246, 255)
C_SOFT_PINK = RGBColor(253, 242, 248)


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_bg_rect(slide, prs, color):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    return bg


def add_chrome(slide, prs, section_label, title_text, slide_num, total_slides, footer_text):
    add_bg_rect(slide, prs, C_BG)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BLUE
    bar.line.fill.background()

    tb_cat = slide.shapes.add_textbox(Inches(0.65), Inches(0.22), Inches(10.5), Inches(0.30))
    tf_c = tb_cat.text_frame
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
    p_c = tf_c.paragraphs[0]
    p_c.text = section_label.upper()
    p_c.font.name = "Calibri"
    p_c.font.size = Pt(10.5)
    p_c.font.bold = True
    p_c.font.color.rgb = C_BLUE

    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.48), Inches(12.0), Inches(0.56))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = title_text
    p_t.font.name = "Calibri"
    p_t.font.size = Pt(23)
    p_t.font.bold = True
    p_t.font.color.rgb = C_NAVY

    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.08), Inches(12.03), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = C_BORDER
    div.line.fill.background()

    tb_f = slide.shapes.add_textbox(Inches(0.65), Inches(7.06), Inches(10.4), Inches(0.30))
    p_f = tb_f.text_frame.paragraphs[0]
    p_f.text = footer_text
    p_f.font.name = "Calibri"
    p_f.font.size = Pt(9.2)
    p_f.font.color.rgb = C_MUTED

    tb_n = slide.shapes.add_textbox(Inches(11.4), Inches(7.06), Inches(1.28), Inches(0.30))
    p_n = tb_n.text_frame.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    p_n.text = f"{slide_num} / {total_slides}"
    p_n.font.name = "Calibri"
    p_n.font.size = Pt(9.5)
    p_n.font.bold = True
    p_n.font.color.rgb = C_NAVY


def add_card(slide, left, top, width, height, title, bullets, accent=C_BLUE, bg=C_WHITE, title_size=13.5, body_size=11.0):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top + Inches(0.12), Inches(0.07), height - Inches(0.24))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(left + Inches(0.20), top + Inches(0.12), width - Inches(0.34), height - Inches(0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = C_NAVY
    p0.space_after = Pt(5)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(body_size)
        p.font.color.rgb = C_TEXT
        p.space_after = Pt(4)
    return card


def add_kpi_tile(slide, left, top, width, height, value, label, sublabel="", accent=C_BLUE, bg=C_WHITE):
    tile = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    tile.adjustments[0] = 0.08
    tile.fill.solid()
    tile.fill.fore_color.rgb = bg
    tile.line.color.rgb = C_BORDER
    tile.line.width = Pt(1)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(left + Inches(0.14), top + Inches(0.12), width - Inches(0.28), height - Inches(0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(21)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(10.8)
    p2.font.bold = True
    p2.font.color.rgb = C_NAVY

    if sublabel:
        p3 = tf.add_paragraph()
        p3.text = sublabel
        p3.font.name = "Calibri"
        p3.font.size = Pt(9.2)
        p3.font.color.rgb = C_MUTED


def add_framed_image(slide, img_path, left, top, max_width, max_height, border_color=C_BORDER):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / float(ih)
    if (max_width / max_height) > aspect:
        fit_h = max_height
        fit_w = fit_h * aspect
    else:
        fit_w = max_width
        fit_h = fit_w / aspect
    x = left + (max_width - fit_w) / 2
    y = top + (max_height - fit_h) / 2
    pic = slide.shapes.add_picture(img_path, int(x), int(y), width=int(fit_w), height=int(fit_h))
    frame = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        pic.left - Inches(0.03),
        pic.top - Inches(0.03),
        pic.width + Inches(0.06),
        pic.height + Inches(0.06),
    )
    frame.fill.background()
    frame.line.color.rgb = border_color
    frame.line.width = Pt(1.1)
    return pic


def style_table(tbl, headers, rows, highlight_rows=None, font_size=10.5):
    hi = set(highlight_rows or [])
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.alignment = PP_ALIGN.CENTER if c_i > 0 else PP_ALIGN.LEFT
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for r_i, rdata in enumerate(rows):
        is_hi = r_i in hi
        bg = C_SOFT_PINK if (is_hi and r_i == 1 and len(hi) == 1) else (C_SOFT_BLUE if is_hi else (C_WHITE if r_i % 2 == 0 else C_BG))
        for c_i, val in enumerate(rdata):
            cell = tbl.cell(r_i + 1, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if c_i > 0 else PP_ALIGN.LEFT
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.bold = is_hi
            p.font.color.rgb = C_BLUE if is_hi else C_TEXT


def get_slides_copy(lang):
    if lang == "tr":
        return {
            "footer": "FlowGuard AI  |  Ankara Üniversitesi Bilgisayar Mühendisliği (Tezli YL)  |  802600715151 Yapay Zeka — Berk Han Tuğrul",
            "cover_badge": "ANKARA ÜNİVERSİTESİ  |  802600715151 YAPAY ZEKA (TEZLİ YL)",
            "cover_title": "FlowGuard AI: Şifreli Ağ Trafiğinde İçeriğe Bakmadan Makine Öğrenmesi, Özel Sinir Ağı ve Dil Modeli ile Saldırı Tespiti",
            "cover_sub": "Çok Modelli Sınıflandırma, Ağırlık Ayarlı Model Stüdyosu, Denetimsiz Anomali Tespiti, Açıklanabilir Yapay Zeka ve Karar Destek Platformu",
            "cover_chips": [
                ("4 Gerçek Kaggle Verisi", "3.97 Milyon+ Ham Trafik Kaydı"),
                ("8 Model + Model Stüdyosu", "XGBoost %99.41 | Özel Ağ %98.09"),
                ("XAI ve Anomali Tespiti", "Integrated Gradients, SHAP & AE"),
                ("Yerel Dil Modeli + RAG", "Ollama (qwen2.5:3b) ve Gemini"),
            ],
            "cover_p1": "Hazırlayan: Berk Han Tuğrul (26812608)  —  Ankara Üniversitesi Bilgisayar Mühendisliği (Tezli Yüksek Lisans)",
            "cover_p2": "Ders: 802600715151 Yapay Zeka  |  Ders Sorumlusu: Prof. Dr. Mehmet Serdar GÜZEL",
            "n1": "Merhaba hocam. Bugün Yapay Zeka dersi kapsamında geliştirdiğim FlowGuard AI projesini sunacağım. Amacımız şifreli ağ trafiğinin içeriğine hiç dokunmadan yalnızca bağlantı istatistikleriyle saldırıları tespit etmek ve dil modeli desteğiyle sistem yöneticisine anlaşılır karar desteği sunmak.",

            "s0_sec": "0. Önbilgi",
            "s0_title": "Web Atakları ve Yöntemleri Hakkında Genel Bilgi",
            "s0_kpis": [
                ("DDoS Saldırıları", "Sistemi Aşırı Yükle Kilitleme", "Yoğun isteklerle sunucuyu yanıt veremez kılma"),
                ("Web Saldırıları", "Uygulama ve Giriş Hedefli", "SQL Enjeksiyonu ve otomatik parola denemeleri"),
                ("Port Taraması", "Açık Servis Keşfi", "Saldırı öncesi aktif portları hızlıca yoklama"),
            ],
            "s0_c1_t": "Başlıca Web ve Ağ Saldırı Yöntemleri",
            "s0_c1_b": [
                "SYN ve HTTP Taşkını (DDoS): Çok sayıda yarım kalan bağlantı veya yoğun web isteğiyle sunucu kaynaklarını tüketir.",
                "SQL Enjeksiyonu (SQLi): Web formları veya adres çubuğu üzerinden veri tabanına izinsiz sorgu göndermeyi amaçlar.",
                "Parola Deneme (Brute Force): Otomatik yazılımlarla kısa sürede çok sayıda kullanıcı adı ve şifre kombinasyonu dener.",
                "Port Taraması (PortScan): Sunucudaki çok sayıda porta ardışık yoklama göndererek açık uygulamaları tespit eder."
            ],
            "s0_c2_t": "Bu Saldırılar Şifreli Trafikte Nasıl İz Bırakır?",
            "s0_c2_b": [
                "Trafik Hızı ve Paket Sıklığı: Normal kullanıcılar saniyede birkaç istek atarken, saldırı araçları ani paket sıçramaları oluşturur.",
                "Zamanlama ve Ritmik Yapı: İnsan gezinmesi düzensiz aralıklarla ilerler; otomatik yazılımlar mekanik ve düzenli aralıklar üretir.",
                "Paket Boyutu Farklılıkları: SQL Enjeksiyonu ve sunucu hata yanıtları, normal web trafiğinden farklı boyut dağılımı gösterir.",
                "Bağlantı Bayrakları: Yanıtsız kalan çok sayıda bağlantı başlatma isteği (SYN), içeriği okumadan dahi belirgin işaret verir."
            ],
            "n0": "Projenin teknik detaylarına geçmeden önce kısaca web ve ağ saldırılarının ne olduğunu özetleyelim. Bu saldırılar şifreli bağlantılar üzerinden yapılsa bile paket hızı, süre, boyut ve bağlantı bayraklarında belirgin istatistiksel izler bırakır.",

            "s2_sec": "1. Problem Tanımı ve Amaç",
            "s2_title": "Şifreli Ağ Trafiğini İçeriği Okumadan Neden Yapay Zeka ile Analiz Etmeliyiz?",
            "s2_kpis": [
                (">%95 HTTPS", "Şifreli İnternet Trafiği", "Paket içeriği dışarıdan okunamaz"),
                ("Sıfır İçerik Okuma", "Gizliliği Koruyan Yaklaşım", "Kişisel veriler ve şifreler açılmaz"),
                ("Karar Desteği", "Otomatik Engelleme Değil", "Yöneticiye anlaşılır özet ve öneri"),
            ],
            "s2_c1_t": "Mevcut Yöntemlerin Karşılaştığı Sorunlar",
            "s2_c1_b": [
                "Klasik güvenlik araçları paket içeriğinde zararlı kelime arar; trafik HTTPS ile şifrelendiğinde içeriği göremez.",
                "Trafiğin şifresini ortada çözmek hem ağı ciddi biçimde yavaşlatır hem de KVKK/GDPR gizlilik kurallarına aykırıdır.",
                "Aşırı yük saldırıları (DDoS), parola denemeleri, port taraması ve SQL Enjeksiyonu şifreli bağlantılarla da yapılabilir.",
                "Sadece 'saldırı var' diyen kara kutu modeller, kararın nedenini ve ne yapılması gerektiğini açıklamaz."
            ],
            "s2_c2_t": "FlowGuard AI ile Önerilen Yaklaşım",
            "s2_c2_b": [
                "Paket içeriğini okumadan yalnızca bağlantı süresi, paket sıklığı, paket boyutu ve TCP bayraklarını inceleriz.",
                "5 hazır model, 1 özgün derin ağ ve Model Stüdyosu'ndan 2 özel ağ olmak üzere 8 modeli karşılaştırırız.",
                "Yalnızca normal trafikle eğitilen Autoencoder + Isolation Forest ile daha önce görülmemiş anomalileri yakalarız.",
                "Açıklanabilir Yapay Zeka (XAI) sonuçlarını yerel bir dil modeliyle sade Türkçe/İngilizce önerilere dönüştürürüz."
            ],
            "n2": "İnternetteki trafiğin neredeyse tamamı şifreli. İçeriği açıp okumak hem gizliliğe aykırı hem yavaş. Bu yüzden yalnızca trafik akışının genel davranışına bakarak makine öğrenmesiyle tespit yapıp sonuçları dil modeliyle yorumlatıyoruz.",

            "s3_sec": "2. Sistem Mimarisi",
            "s3_title": "Uçtan Uca Beş Aşamalı FlowGuard AI Mimarisi",
            "s3_kpis": [
                ("Esnek Veri Girişi", "CSV ve PCAP Desteği", "Farklı veri setleri otomatik eşlenir"),
                ("3 Paralel Yapay Zeka", "8 Model + Anomali + XAI", "Hızlı tahmin ve karar açıklaması"),
                ("Yerel Dil Modeli", "TF-IDF Bilgi Tabanı + Ollama", "Veriler dış sunuculara gitmeden özet"),
            ],
            "n3": "Sistemimiz beş aşamalı çalışıyor: yüklenen CSV veya PCAP dosyaları önce 35 standart özelliğe dönüştürülüyor; ardından 8 sınıflandırıcı, denetimsiz anomali dedektörü ve XAI motoru paralel çalışıp dil modeli destekli web arayüzüne aktarılıyor.",

            "s4_sec": "3. Veri Temsili ve Özellikler",
            "s4_title": "İçeriğe Bakmadan Çıkarılan 35 Standart Trafik Özelliği (5 Grup)",
            "s4_groups": [
                ("1. Trafik Hızı (4 özellik)", ["Saniyedeki bayt ve paket sayıları (giden/gelen).", "Ani yoğunluk yaratan DDoS saldırılarını hızla ayırır."]),
                ("2. TCP Bayrakları (6 özellik)", ["Bağlantı başlatma, bitirme ve veri iletim bayrakları (SYN, ACK, PSH, RST, FIN, URG).", "Yarım kalan bağlantıları ve tarama denemelerini gösterir."]),
                ("3. Paket Boyutları (12 özellik)", ["Giden/gelen en küçük, en büyük, ortalama boyut ve varyans.", "SQL Enjeksiyonu gibi sıra dışı istek boyutlarını yakalar."]),
                ("4. Zamanlama ve Aralıklar (7 özellik)", ["Toplam bağlantı süresi ve paketler arası bekleme süreleri.", "Otomatik bot ve parola deneme yazılımlarının ritmini açığa çıkarır."]),
                ("5. Port ve Trafik Dengesi (6 özellik)", ["Hedef port, toplam paket sayıları ve indirme/yükleme oranı.", "Normal web gezinmesini olağandışı isteklerden ayırır."]),
            ],
            "s4_banner": "Otomatik Veri Temizleme: Farklı sütun adlarını otomatik eşler, sonsuz değerleri temizler, eksikleri medyanla doldurur ve Z-skoru ile ölçekler.",
            "n4": "Paket içeriğine bakmadan çıkardığımız 35 sayısal özelliği beş anlaşılır gruba ayırdık. Bu beş grup aynı zamanda Model Stüdyosu'ndaki ağırlık kontrolünün temelini oluşturuyor.",

            "s5_sec": "4. Derin Öğrenme ve Model Stüdyosu",
            "s5_title": "Özgün Derin Ağ (DeepFlowGuardNet) ve Ağırlık Ayarlı Model Stüdyosu",
            "s5_blocks": [
                ("Girdi Vektörü", "35 Özellik\nZ-Skoru"),
                ("Ağırlık Kapısı", "5 Grup (0–3×)\nÖğrenilebilir"),
                ("1D-CNN Dalı", "Conv(1→16→32)\n+ Ham Birleşim"),
                ("Dikkat + Artık", "SE-Attention\n2× Artık Blok"),
                ("Sınıf Çıktısı", "6 Trafik Sınıfı\nSoftmax"),
            ],
            "s5_c1_t": "Özgün Modelimiz: DeepFlowGuardNet",
            "s5_c1_b": [
                "İki 1D-Evrişim katmanı (1→32→64, k=3) birbirine bağlı trafik istatistiklerindeki örüntüleri yakalar.",
                "Squeeze-and-Excitation (SE) dikkat katmanı her bağlantı için önemli kanallara daha yüksek ağırlık verir.",
                "İki artık yoğun katman (64→128→64, LayerNorm, LeakyReLU) derin eğitimde kararlılık sağlar.",
                "PyTorch üzerinde türevlenebilir olduğu için doğrudan Integrated Gradients açıklaması üretebilir."
            ],
            "s5_c2_t": "Model Stüdyosu: 2 Özel PyTorch Modeli",
            "s5_c2_b": [
                "Kullanıcı 5 özellik grubunun ağırlığını (0–3×), katman genişliğini ve aktivasyon fonksiyonunu seçer.",
                "Ağırlıklı ham vektör (35) ile 1D-CNN çıktısı (32) birleştirilerek (67 boyut) daha zengin temsil kurulur.",
                "StudioFlowNet-Default: Tüm ağırlıklar 1.0×, 128→64 ReLU, 10 tur (59.740 parametre).",
                "StudioFlowNet-Tuned: Önemli gruplara 1.2×–2.2× ağırlık, nadir web sınıflarına yüksek kayıp ağırlığı, 256→128 GELU, 20 tur (189.212 param)."
            ],
            "n5": "Projede hazır modellere ek olarak özgün DeepFlowGuardNet ağını ve kullanıcının ağırlık ve mimariyle oynayabildiği Model Stüdyosu'nu geliştirdik. Stüdyoda biri varsayılan diğeri ayarlanmış iki özel model oluşturduk.",

            "s6_sec": "5. Veri Setleri ve Test Planı",
            "s6_title": "4 Gerçek Kaggle Veri Seti Üzerinde 8 Modelin Kapsamlı Testi",
            "s6_hdr": ["Kaggle Veri Seti", "Toplam Kayıt", "Test Düzeni", "Eşleşen Öz.", "Sınıflar ve Testteki Amacı"],
            "s6_rows": [
                ["cicids2017_cleaned.csv (CIC-IDS2017)", "2.520.751", "60.143 (45k / 15k)", "31 / 35", "6 sınıf — Ana 8-model kıyaslaması ve Model Stüdyosu"],
                ["Friday-Afternoon-DDos.csv (CIC-DDoS2019)", "225.745", "15.000 (11.2k / 3.8k)", "35 / 35", "Normal, SYN DDoS — Tam sütunlu doğrudan aktarım"],
                ["02-16-2018.csv (CSE-CIC-IDS2018)", "1.048.575", "15.000 (11.2k / 3.8k)", "33 / 35", "Normal, HTTP DDoS — Bulut trafiğinde uyum testi"],
                ["UNSW_NB15_testing-set.csv (UNSW-NB15)", "175.341", "15.000 (11.2k / 3.8k)", "13 / 35", "5 eşleşen sınıf — Eksik sütunlara (13/35) dayanıklılık"],
            ],
            "s6_c1_t": "Ana Eğitim ve Test Dağılımı (60.143 Gerçek Kayıt)",
            "s6_c1_b": [
                "20.000 Normal  |  10.000 HTTP DDoS  |  10.000 SYN DDoS",
                "10.000 Port Taraması  |  8.000 Parola Deneme  |  2.143 SQL Enjeksiyonu",
                "8 modelin tamamı birebir aynı %75 eğitim / %25 test (15.036 kayıt) ayrımında ölçüldü."
            ],
            "s6_c2_t": "İki Aşamalı Adil Karşılaştırma",
            "s6_c2_b": [
                "1. Doğrudan Test: CIC-IDS2017 ile eğitilen 8 model diğer veri setlerinde hiç dokunulmadan test edildi.",
                "2. Yeniden Eğitim: Her veri setinde 8 model ve denetimsiz anomali modeli sıfırdan yeniden eğitildi.",
                "Her deneyde XAI doğruluğu ve yerel Ollama (qwen2.5:3b) yanıt süresi de kaydedildi."
            ],
            "n6": "Sentetik verilerle yetinmedik; Kaggle'dan toplam 3.97 milyon ham kayıt içeren dört gerçek veri seti üzerinde 8 modeli hem doğrudan test ettik hem de her veri setinde yeniden eğiterek kıyasladık.",

            "s7_sec": "6. Ana Deney Sonuçları",
            "s7_title": "Gerçek CIC-IDS2017 Testinde 8 Modelin Performansı (n = 15.036)",
            "s7_kpis": [
                ("%99.41", "XGBoost Ağırlıklı F1", "0.9999 AUC | 0.0020 ms/kayıt"),
                ("%98.10", "StudioFlowNet-Tuned", "Sinir Ağları 1.si | 0.9988 AUC"),
                ("%97.08", "StudioFlowNet-Default", "Varsayılan Özel Ağ | 0.0023 ms"),
                ("<0.025 ms", "Yüksek Tahmin Hızı", "CPU'da saniyede 310 bin+ kayıt"),
            ],
            "n7": "15.036 gerçek test kaydında ağaç tabanlı XGBoost %99.41 ile birinci oldu. Sinir ağları arasında ise Model Stüdyosu'nda ayarladığımız StudioFlowNet-Tuned %98.10 ile hem varsayılan özel modeli hem MLP'yi hem de DeepFlowGuardNet'i açık ara geçti.",

            "s8_sec": "7. Model Stüdyosu Deneyi",
            "s8_title": "Ağırlık, Mimari ve Hiperparametre Değişikliğinin Somut Etkisi",
            "s8_c1_t": "Varsayılan Modelden Ayarlı Modele Geçiş",
            "s8_c1_b": [
                "Özellik Ağırlıkları: Hepsi 1.0× yerine Paket Boyutu 2.2×, Zamanlama 1.8×, Port 1.6×, TCP 1.4×, Hız 1.2×.",
                "Sınıf Kayıp Ağırlıkları: Nadir web saldırıları için SQL Enjeksiyonu 2.2× ve Parola Deneme 1.5×.",
                "Ağ Yapısı: 128→64 ReLU (59.7k param, 10 tur) yerine 256→128 GELU Kaiming, Dropout 0.12 (189.2k param, 20 tur)."
            ],
            "s8_c2_t": "Test Kümesinde Elde Edilen İyileşmeler",
            "s8_c2_b": [
                "Genel doğruluk +1.02 puan (%97.07 → %98.09), Makro F1 +1.33 puan (%96.14 → %97.47) arttı.",
                "En zor azınlık sınıfı SQL Enjeksiyonu F1 +3.76 puan (%89.10 → %92.86); Parola Deneme +2.24 puan yükseldi.",
                "Normal trafikteki hatalı alarm sayısı %33 düştü (303 → 202); ağ eğitimde Hız ve Zamanlama ağırlıklarını artırdı."
            ],
            "n8": "Burada Model Stüdyosu'nda yaptığımız değişikliklerin net karşılığını görüyoruz: özellikle nadir görülen SQL Enjeksiyonunda +3.76 puan, parola denemelerinde +2.24 puan artış aldık ve hatalı alarmları üçte bir azalttık.",

            "s9_sec": "8. Farklı Veri Setlerine Uyum",
            "s9_title": "4 Gerçek Veri Setinde Doğrudan Aktarım ve Yeniden Eğitim Sonuçları",
            "s9_c1_t": "CIC-DDoS2019 (35/35 sütun)",
            "s9_c1_b": ["Ağaç modelleri doğrudan testte %99.62; yeniden eğitimde her iki Stüdyo modeli %99.89."],
            "s9_c2_t": "CSE-CIC-IDS2018 (Bulut)",
            "s9_c2_b": ["Ortam farkı doğrudan testi düşürür; ~5 sn yeniden eğitimde Ayarlı model %99.87 (0.9996 AUC)."],
            "s9_c3_t": "UNSW-NB15 (13/35 sütun)",
            "s9_c3_b": ["22 eksik sütun doğrudan testi zorlar; yeniden eğitimde Ayarlı model %78.96 ile sinir ağları 1.si."],
            "n9": "Farklı veri setlerinde çok değerli bir makine öğrenmesi bulgusu elde ettik: veri setine güçlü biçimde ayarlanan model kendi ortamında çok yüksek skor alırken yeni ortama doğrudan aktarımda hassaslaşabiliyor; ancak 5 saniyelik yeniden eğitimle tüm ortamlarda sinir ağları arasında 1. sıraya çıkıyor.",

            "s10_sec": "9. Hata Analizi ve Anomali Tespiti",
            "s10_title": "StudioFlowNet-Tuned Hata Matrisi ve Denetimsiz Anomali Tespiti",
            "s10_c1_t": "Sınıf Bazlı Yakalama Oranları",
            "s10_c1_b": ["SYN DDoS %99.9, Port Taraması %99.8, HTTP DDoS %98.8, Parola Deneme %98.5 ve SQL Enjeksiyonu %97.0."],
            "s10_c2_t": "Yalnızca Normal Veri ile Eğitim (Autoencoder + Isolation Forest)",
            "s10_c2_b": ["Tek bir saldırı etiketi kullanmadan bulut verisinde 0.9973, yeni görülmemiş saldırılarda 0.9888 ROC-AUC."],
            "n10": "Sol tarafta ayarlı özel modelimizin tüm sınıflardaki yüksek yakalama oranlarını, sağda ise yalnızca normal trafikle eğitilen Autoencoder + Isolation Forest modelinin hiç görmediği saldırılardaki başarısını görüyoruz.",

            "s11_sec": "10. Açıklanabilir Yapay Zeka (XAI)",
            "s11_title": "Model Neden Bu Kararı Verdi? Matematiksel Açıklamalar ve Özellik Önemi",
            "s11_c_t": "Dört Canlı Açıklama Yöntemi",
            "s11_c_b": [
                "Integrated Gradients (64 adım): Her özelliğin tahmine katkısını hesaplar; doğrulama hatası Δ = 0.00612.",
                "Kesin TreeSHAP: XGBoost ve LightGBM ağaç kararları için yaklaşık olmayan Shapley katkıları.",
                "64-Kanal Dikkat Ağırlıkları: Sinir ağının o bağlantıda hangi kanalları öne çıkardığını gösterir (ort. 33.1/64).",
                "Karşıt Senaryo ('Ne Değişmeli?'): Şüpheli kaydın normal sayılması için gereken en küçük değişim (%100 başarı).",
                "Toplam Süre: Tek kayıt için tüm açıklamalar 119.7 ms içinde hesaplanır."
            ],
            "n11": "Modelin kararını sadece olasılık olarak bırakmıyoruz. Integrated Gradients, TreeSHAP, dikkat ağırlıkları ve 'normal olması için ne değişmeli?' analiziyle her karar matematiksel olarak doğrulanabilir hale geliyor.",

            "s12_sec": "11. Bilgi Destekli Dil Modeli (RAG + LLM)",
            "s12_title": "Sayısal Sonuçları Anlaşılır Önerilere Dönüştüren Yerel ve Bulut LLM Katmanı",
            "s12_hdr": ["Dil Modeli Seçeneği", "Kullanılan Motor", "Ölçülen Süre", "Veri Gizliliği", "Kullanım Amacı"],
            "s12_rows": [
                ["Yerel Bilgi Tabanı", "TF-IDF Eşleme + Özetleyici", "2.6 – 3.2 ms", "%100 Çevrimdışı", "İnternetsiz ortamda anlık kural tabanlı özet"],
                ["Yerel Ollama LLM", "Bilgisayarda qwen2.5:3b", "1.49 – 4.04 sn", "Veri Dışarı Çıkmaz", "Gizlilik uyumlu doğal Türkçe/İngilizce asistan"],
                ["Google Gemini API", "Gemini 3.x / 2.5 Flash-Lite", "İsteğe Bağlı", "Kullanıcı Anahtarı", "Yüksek kapasiteli bulut tabanlı yorumlama"],
            ],
            "s12_c1_t": "Dil Modeline Gönderilen Yapılandırılmış Bağlam",
            "s12_c1_b": [
                "Yerel TF-IDF arama motoru 12 kısa rehber belgeden en ilgili bölümü bulur (kosinüs benzerliği 0.181–0.215).",
                "8 modelin ortak kararı, en etkili XAI özellikleri, karşıt senaryo farkları ve anomali skoru modele verilir.",
                "Kullanıcı hangi sağlayıcıyı seçerse yalnızca o çalışır; gizlilik kontrolü tamamen kullanıcıdadır."
            ],
            "s12_c2_t": "Sistem Yöneticisine Sağlanan Fayda",
            "s12_c2_b": [
                "Siber güvenlik uzmanı olmayan bir bilgisayar mühendisinin de kolayca anlayacağı sade olay özeti.",
                "Hangi istatistiklerin normalden saptığının açık ve kısa maddelerle anlatılması.",
                "Temel hız sınırlama ve erişim kısıtlama önerileri + tek tıkla indirilebilir HTML özet raporu."
            ],
            "n12": "Sayısal XAI çıktıları yerel TF-IDF bilgi tabanıyla zenginleştirilip yerel bilgisayarda çalışan Ollama qwen2.5:3b modeline veriliyor. Böylece trafik verileri dışarı çıkmadan anlaşılır özet ve temel önlem önerileri üretiliyor.",

            "s13_sec": "12. Canlı Web Uygulaması",
            "s13_title": "React + Material UI Arayüzü: 8 Modelin Karşılaştırmalı İncelenmesi",
            "s13_c_t": "Uygulama Özellikleri",
            "s13_c_b": [
                "FastAPI (Python) arka ucu ve React + Material UI (MUI) modern web arayüzü.",
                "Açık ve Koyu Tema desteği ile kalıcı Türkçe / İngilizce dil geçişi.",
                "Kullanıcı kendi CSV veya PCAP dosyasını yükleyip tüm modelleri yan yana karşılaştırabilir.",
                "Doğruluk, F1 skorları, model uyumu, tahmin süresi ve şüpheli kayıt tablosu canlı güncellenir.",
                "İncelenen kayıtlar tek tıkla yazdırılabilir HTML rapor olarak dışa aktarılabilir."
            ],
            "n13": "Bu slaytta geliştirdiğimiz web uygulamasının ana ekranını görüyoruz. Kullanıcı kendi CSV veya PCAP dosyasını yükleyip tüm modelleri tek ekranda karşılaştırabiliyor.",

            "s14_sec": "13. Canlı Web Uygulaması",
            "s14_title": "Etkileşimli Karar Açıklama Ekranı ve Canlı PyTorch Model Stüdyosu",
            "s14_cap_l": "Akış Detayları: Yerel Ollama (qwen2.5:3b) Özeti + XAI Katkıları + 'Ne Değişmeli?' + Anomali Skoru",
            "s14_cap_r": "Model Stüdyosu: Canlı Sinir Ağı Diyagramı ve 5 Özellik Grubu Ağırlık Sürgüleri",
            "n14": "Solda tek bir şüpheli kaydın yerel Ollama özeti, XAI grafikleri ve anomali skoru; sağda ise kullanıcının ağırlık ve katmanları değiştirip canlı model eğitebildiği Model Stüdyosu görülüyor.",

            "s15_sec": "14. Kısıtlar, Testler ve Gelecek Çalışmalar",
            "s15_title": "Projenin Sınırları, Yazılım Doğrulama Sonuçları ve Geliştirme Planı",
            "s15_c1_t": "Bilinen Kısıtlar",
            "s15_c1_b": [
                "Veri Dağılımı Değişimi: Farklı bir ağ ortamına geçildiğinde veya sütunlar eksik olduğunda kısa bir yeniden eğitim gerekir.",
                "Saldırı Gizleme Girişimleri: Paket boyutlarını ve sürelerini yapay olarak değiştiren saldırılara karşı ek eğitim çalışması yapılmalıdır.",
                "Karar Destek Kapsamı: Uygulama trafik kayıtlarını analiz edip öneri sunar; ağı otomatik olarak kesmez."
            ],
            "s15_c2_t": "Gelecek Geliştirme Planı",
            "s15_c2_b": [
                "Canlı Ağ İzleme: Dosya yüklemeye ek olarak gerçek zamanlı ağ arayüzünden akış toplama modu.",
                "Hızlı Donanım Desteği: Büyük ağlar için modellerin daha hafif biçimlerle (ONNX / GPU) hızlandırılması.",
                "Sürekli Öğrenme: Yeni normal trafik örnekleriyle anomali eşiklerinin otomatik güncellenmesi."
            ],
            "s15_kpis": [
                ("27 / 27 BAŞARILI", "Otomatik Yazılım Testleri", "Dosya yükleme, 8 model, XAI, anomali, stüdyo ve RAG"),
                ("14 / 14 BAŞARILI", "Genel Sistem Kontrolü", "API sağlığı, PCAP okuma, HTML rapor ve canlı Ollama"),
                ("0 Arayüz Hatası", "Canlı Tarayıcı Testi", "Açık/Koyu tema ve TR/EN tüm sekmeler doğrulandı"),
            ],
            "n15": "Kısıtları şeffaf biçimde değerlendirdik ve yazılımın tüm modüllerini 27 otomatik test, 14 genel kontrol ve canlı tarayıcı testleriyle doğruladık.",

            "s16_title": "Sonuç ve Temel Çıkarımlar",
            "s16_items": [
                ("1. İçeriğe Bakmadan Yüksek Başarım", "Yalnızca 35 trafik istatistiğiyle gerçek CIC-IDS2017 verisinde XGBoost %99.41, ayarlı özel sinir ağımız %98.10 W-F1 başarımına ulaştı."),
                ("2. Ağırlık ve Mimari Ayarının Somut Etkisi", "Model Stüdyosu'nda yapılan düzenlemeler SQL Enjeksiyonu F1 skorunu +3.76 puan, Parola Deneme F1'ini +2.24 puan artırdı; hatalı alarmları %33 azalttı."),
                ("3. 4 Gerçek Veri Seti ve Denetimsiz Anomali", "Yalnızca normal veriyle eğitilen Autoencoder + Isolation Forest bulut verisinde 0.9973, yeni saldırı örüntülerinde 0.9888 ROC-AUC yakaladı."),
                ("4. Açıklanabilir ve Gizlilik Dostu Karar Desteği", "Matematiksel XAI (Δ=0.00612), %100 karşıt senaryo analizi ve yerel Ollama (qwen2.5:3b) ile karmaşık kayıtlar anlaşılır önerilere dönüştürüldü."),
            ],
            "s16_q1": "Dinlediğiniz İçin Teşekkür Ederim  —  Sorularınız ve Canlı Uygulama Gösterimi",
            "s16_q2": "Berk Han Tuğrul (26812608)  |  Ankara Üniversitesi Bilgisayar Mühendisliği (Tezli YL)  |  Prof. Dr. Mehmet Serdar GÜZEL",
            "n16": "Özetle FlowGuard AI, şifreli ağ trafiğinde içerik okumadan yüksek doğruluklu sınıflandırma, kullanıcı ayarlı özel sinir ağı, denetimsiz anomali tespiti, açıklanabilir yapay zeka ve yerel dil modeli desteğini tek çatı altında sunmaktadır. Dinlediğiniz için teşekkür ederim, sorularınızı yanıtlamaktan memnuniyet duyarım.",
        }

    # ENGLISH VERSION (Clean Computer Science & AI Style)
    return {
        "footer": "FlowGuard AI  |  Ankara University M.Sc. Computer Engineering  |  802600715151 Artificial Intelligence — Berk Han Tuğrul",
        "cover_badge": "ANKARA UNIVERSITY  |  802600715151 ARTIFICIAL INTELLIGENCE (M.SC.)",
        "cover_title": "FlowGuard AI: Encrypted Network Traffic Classification with Multi-Model ML, Custom Neural Studio, XAI & Local LLMs",
        "cover_sub": "Zero-Payload DDoS & Web Attack Detection, Unsupervised Anomaly Detection, Feature-Weighted Neural Networks & Decision Support",
        "cover_chips": [
            ("4 Real Kaggle Datasets", "3.97M+ Raw Traffic Records"),
            ("8 Models + Model Studio", "XGBoost 99.41% | Tuned Net 98.09%"),
            ("XAI & Anomaly Detection", "Integrated Gradients, SHAP & AE"),
            ("Local LLM + TF-IDF RAG", "Ollama (qwen2.5:3b) & Gemini"),
        ],
        "cover_p1": "Presenter: Berk Han Tuğrul (26812608)  —  Ankara University, Computer Engineering (M.Sc. with Thesis)",
        "cover_p2": "Course: 802600715151 Yapay Zeka (Artificial Intelligence)  |  Instructor: Prof. Dr. Mehmet Serdar GÜZEL",
        "n1": "Welcome everyone. Today I present FlowGuard AI, developed for our Artificial Intelligence course. Our goal is to detect web attacks and DDoS floods in encrypted traffic strictly from flow statistics—without reading packet contents—and provide clear LLM-assisted explanations.",

        "s0_sec": "0. Background",
        "s0_title": "Overview of Web Attacks and Common Attack Methods",
        "s0_kpis": [
            ("DDoS Attacks", "Overloading Services", "Flooding servers with massive concurrent traffic"),
            ("Web Attacks", "Targeting App & Login", "SQL Injection and automated password guessing"),
            ("Port Scanning", "Service Discovery", "Probing many ports rapidly before an attack"),
        ],
        "s0_c1_t": "Common Web & Network Attack Methods",
        "s0_c1_b": [
            "SYN & HTTP Floods (DDoS): Exhaust server memory and bandwidth using thousands of half-open connections or rapid web requests.",
            "SQL Injection (SQLi): Sends crafted database queries through web forms or URLs to read or modify unauthorized data.",
            "Credential Brute Force: Uses automated scripts to test large lists of username and password combinations rapidly.",
            "Port Scanning (PortScan): Probes sequential server ports in milliseconds to map out running services and entry points."
        ],
        "s0_c2_t": "How These Attacks Leave Footprints in Encrypted Traffic",
        "s0_c2_b": [
            "Packet Rate & Volume: Normal browsing generates modest bursts, while DDoS and bots create sharp spikes in packets per second.",
            "Timing & Inter-Arrival Gaps: Human browsing has irregular pauses; automated attack scripts produce repetitive, uniform timing.",
            "Packet Size Distribution: Crafted SQLi payloads and repeated error responses alter packet length mean and variance.",
            "Connection Control Flags: High counts of unanswered connection-start (SYN) flags reveal floods and scans without reading content."
        ],
        "n0": "Before diving into the AI architecture, let's briefly review the main web and DDoS attack types studied in this project. Even over encrypted HTTPS, each method produces clear statistical footprints in speed, timing, packet size, and TCP flags.",

        "s2_sec": "1. Problem & Motivation",
        "s2_title": "Why Analyze Encrypted Network Traffic Without Reading Packet Contents?",
        "s2_kpis": [
            (">95% HTTPS", "Encrypted Web Traffic", "Packet contents cannot be inspected"),
            ("Zero Payload Read", "Privacy-Preserving Design", "Respects GDPR/KVKK data privacy"),
            ("Decision Support", "Human-in-the-Loop", "Clear summaries & practical advice"),
        ],
        "s2_c1_t": "Challenges With Traditional Inspection",
        "s2_c1_b": [
            "Classic security tools search packet contents for attack strings, which fails when web traffic is encrypted via HTTPS/TLS.",
            "Decrypting traffic on proxy servers adds heavy latency and raises legal privacy concerns under GDPR and KVKK.",
            "High-volume DDoS floods, automated password brute-force, port scans, and SQL Injection still occur over encrypted links.",
            "Black-box ML models output numeric probabilities without explaining why a connection is suspicious or what to do next."
        ],
        "s2_c2_t": "Our Approach in FlowGuard AI",
        "s2_c2_b": [
            "Analyze only 35 statistical flow attributes (duration, packet rate, packet sizes, and basic TCP flags)—zero payload access.",
            "Compare 8 models: 5 standard baselines, our DeepFlowGuardNet self-model, and 2 Custom Model Studio networks.",
            "Flag unfamiliar attack patterns with an unsupervised Autoencoder + Isolation Forest trained strictly on normal traffic.",
            "Translate mathematical Explainable AI (XAI) outputs into plain-language summaries using a local LLM + TF-IDF knowledge base."
        ],
        "n2": "Over 95% of web traffic is encrypted. Instead of breaking encryption, FlowGuard relies purely on flow metadata and combines supervised models, unsupervised anomaly detection, XAI, and local LLM decision support.",

        "s3_sec": "2. System Architecture",
        "s3_title": "End-to-End Five-Stage FlowGuard AI Pipeline",
        "s3_kpis": [
            ("Flexible Input", "CSV & PCAP Support", "Auto-aligns heterogeneous datasets"),
            ("3 Parallel AI Engines", "8 Models + Anomaly + XAI", "Fast prediction + transparent logic"),
            ("Private Local LLM", "TF-IDF Retrieval + Ollama", "Zero external data transfer by default"),
        ],
        "n3": "Uploaded CSV or PCAP files are aligned into 35 standard features and evaluated in parallel by 8 classifiers, an unsupervised anomaly detector, and an XAI module before being summarized by our local RAG-LLM assistant.",

        "s4_sec": "3. Data Representation",
        "s4_title": "35 Standard Zero-Payload Flow Features Organized Into 5 Groups",
        "s4_groups": [
            ("1. Traffic Speed (4 features)", ["Bytes per second and packets per second (upload/download).", "Quickly identifies high-volume DDoS surges."]),
            ("2. TCP Flags (6 features)", ["Connection control flags (SYN, ACK, PSH, RST, FIN, URG).", "Exposes half-open connections and port scans."]),
            ("3. Packet Sizes (12 features)", ["Min, max, mean, std, total bytes, and variance of packet lengths.", "Distinguishes unusual SQL Injection request sizes."]),
            ("4. Timing & Gaps (7 features)", ["Total connection duration and time gaps between packets.", "Captures automated bot and brute-force timing patterns."]),
            ("5. Port & Balance (6 features)", ["Destination port, packet counts, header lengths, download/upload ratio.", "Separates normal browsing from targeted web probes."]),
        ],
        "s4_banner": "Automatic Preprocessing: Fuzzy column matching across datasets, infinite-value scrubbing, median imputation, and Z-score scaling.",
        "n4": "All 35 flow statistics fall into five intuitive groups. These exact five groups also serve as the adjustable feature-weight controls in Custom Model Studio.",

        "s5_sec": "4. Deep Learning & Model Studio",
        "s5_title": "Self-Model (DeepFlowGuardNet) & Feature-Weighted Model Studio",
        "s5_blocks": [
            ("Input Vector", "35 Features\nZ-Score"),
            ("Weight Gate", "5 Groups (0–3×)\nLearnable"),
            ("1D-CNN Branch", "Conv(1→16→32)\n+ Raw Concat"),
            ("Attention + Res", "SE-Attention\n2× ResDense"),
            ("Class Output", "6 Flow Classes\nSoftmax"),
        ],
        "s5_c1_t": "Custom Self-Model: DeepFlowGuardNet",
        "s5_c1_b": [
            "Two 1D-Convolutional layers (1→32→64, k=3) capture local relationships across statistical flow metrics.",
            "Squeeze-and-Excitation (SE) attention dynamically scales each channel's importance per flow.",
            "Two Residual Dense blocks (64→128→64, LayerNorm, LeakyReLU) maintain smooth gradient flow.",
            "Full PyTorch differentiability enables exact Integrated Gradients and What-If counterfactual explanations."
        ],
        "s5_c2_t": "Model Studio: Two Custom PyTorch Models",
        "s5_c2_b": [
            "Users set initial weights (0.0×–3.0×) for all 5 feature groups plus custom architecture and class weights.",
            "Concatenates the weighted raw vector (35) with the 1D-CNN branch (32) into 67 features before attention.",
            "StudioFlowNet-Default: Uniform 1.0× weights, 128→64 ReLU, 10 epochs (59,740 parameters).",
            "StudioFlowNet-Tuned: Prioritized 1.2×–2.2× weights, minority web-attack loss weights, 256→128 GELU, 20 epochs (189,212 params)."
        ],
        "n5": "Beyond standard ML baselines, we built DeepFlowGuardNet and an interactive Model Studio where we systematically compared a Default custom network against a Tuned network with modified weights, layers, and hyperparameters.",

        "s6_sec": "5. Datasets & Protocol",
        "s6_title": "Four Real Kaggle Datasets Evaluated Across All Eight Models",
        "s6_hdr": ["Kaggle Dataset", "Raw Rows", "Eval. Split", "Mapped Feat.", "Classes & Experimental Purpose"],
        "s6_rows": [
            ["cicids2017_cleaned.csv (CIC-IDS2017)", "2,520,751", "60,143 (45k / 15k)", "31 / 35", "6 classes — Primary 8-model & Model Studio study"],
            ["Friday-Afternoon-DDos.csv (CIC-DDoS2019)", "225,745", "15,000 (11.2k / 3.8k)", "35 / 35", "Normal, SYN Flood — Full-schema direct transfer"],
            ["02-16-2018.csv (CSE-CIC-IDS2018)", "1,048,575", "15,000 (11.2k / 3.8k)", "33 / 35", "Normal, HTTP Flood — Cloud distribution shift test"],
            ["UNSW_NB15_testing-set.csv (UNSW-NB15)", "175,341", "15,000 (11.2k / 3.8k)", "13 / 35", "5 mapped classes — Missing-columns (13/35) test"],
        ],
        "s6_c1_t": "Primary Stratified Dataset (60,143 Real Flows)",
        "s6_c1_b": [
            "20,000 Normal  |  10,000 HTTP Flood  |  10,000 SYN Flood",
            "10,000 PortScan  |  8,000 BruteForce  |  2,143 SQL Injection",
            "All 8 models trained and tested on the identical 75/25 split (15,036 held-out test flows)."
        ],
        "s6_c2_t": "Two-Stage Fair Evaluation",
        "s6_c2_b": [
            "Stage 1 (Direct Transfer): Test the 8 CIC-IDS2017 models directly on the other three datasets without retraining.",
            "Stage 2 (Local Retraining): Retrain all 8 models and the normal-only anomaly detector on each dataset.",
            "Measure XAI verification error and local Ollama (qwen2.5:3b) response times across every dataset."
        ],
        "n6": "All benchmarks were executed from scratch on four real Kaggle datasets totaling 3.97 million raw records, testing both direct transfer and local retraining across all eight models.",

        "s7_sec": "6. Main Experimental Results",
        "s7_title": "Eight-Model Comparison on Real CIC-IDS2017 (n = 15,036 Test Flows)",
        "s7_kpis": [
            ("99.41%", "XGBoost Weighted F1", "0.9999 AUC | 0.0020 ms/flow"),
            ("98.10%", "StudioFlowNet-Tuned", "#1 Neural Model | 0.9988 AUC"),
            ("97.08%", "StudioFlowNet-Default", "Default Studio | 0.0023 ms"),
            ("<0.025 ms", "High Prediction Speed", ">310k flows/sec on CPU (Tuned)"),
        ],
        "n7": "On 15,036 held-out real CIC-IDS2017 flows, XGBoost leads at 99.41% W-F1. Among neural architectures, our tuned Model Studio network ranks first at 98.10% W-F1—beating Default, MLP, and DeepFlowGuardNet.",

        "s8_sec": "7. Model Studio Experiment",
        "s8_title": "Impact of Feature Weights, Architecture & Hyperparameter Tuning",
        "s8_c1_t": "Changes From Default to Tuned",
        "s8_c1_b": [
            "Feature Weights: Uniform 1.0× → Packet Sizes 2.2×, Timing 1.8×, Port 1.6×, TCP Flags 1.4×, Speed 1.2×.",
            "Minority Loss Weights: Uniform 1.0× → SQL Injection 2.2×, BruteForce 1.5×, HTTP Flood 1.1×.",
            "Architecture: 128→64 ReLU (59.7k params, 10 ep) → 256→128 GELU Kaiming, Dropout 0.12 (189.2k, 20 ep)."
        ],
        "s8_c2_t": "Measured Test-Set Improvements",
        "s8_c2_b": [
            "Overall Accuracy +1.02 pp (97.07% → 98.09%); Macro F1 +1.33 pp (96.14% → 97.47%).",
            "Hardest minority class SQL Injection F1 +3.76 pp (89.10% → 92.86%); BruteForce +2.24 pp.",
            "False alarms on normal traffic dropped 33% (303 → 202); training consistently lifted Speed & Timing weights."
        ],
        "n8": "Tuning feature weights, minority class weights, and network width in Model Studio delivered +3.76 pp F1 on SQL Injection, +2.24 pp on BruteForce, and cut false alarms on normal traffic by one-third.",

        "s9_sec": "8. Cross-Dataset Generalization",
        "s9_title": "Direct Transfer vs. Local Retraining Across 4 Real Kaggle Datasets",
        "s9_c1_t": "CIC-DDoS2019 (35/35 cols)",
        "s9_c1_b": ["Tree models transfer directly at 99.62% W-F1; retrained Studio models both reach 99.89%."],
        "s9_c2_t": "CSE-CIC-IDS2018 (Cloud)",
        "s9_c2_b": ["Cloud shift reduces direct transfer; ~5s local retrain brings Tuned to 99.87% (0.9996 AUC)."],
        "s9_c3_t": "UNSW-NB15 (13/35 cols)",
        "s9_c3_b": ["Missing 22 columns limits direct transfer; retrained Tuned leads neural models at 78.96% Acc."],
        "n9": "Cross-dataset testing demonstrates a realistic machine learning trade-off: strong specialization improves source-domain accuracy but benefits from brief (~5 s) local retraining when moving to new network environments.",

        "s10_sec": "9. Error Analysis & Anomaly Detection",
        "s10_title": "StudioFlowNet-Tuned Confusion Matrix & Normal-Only Anomaly AUC",
        "s10_c1_t": "Per-Class Detection Rates (StudioFlowNet-Tuned)",
        "s10_c1_b": ["99.9% SYN Flood, 99.8% PortScan, 98.8% HTTP Flood, 98.5% BruteForce, and 97.0% SQL Injection recall."],
        "s10_c2_t": "Normal-Only Unsupervised Model (Autoencoder + Isolation Forest)",
        "s10_c2_b": ["Zero attack labels needed: 0.9973 Hybrid ROC-AUC on cloud CSE-CIC-2018 & 0.9888 on novel unseen patterns."],
        "n10": "Left confirms balanced per-class detection for StudioFlowNet-Tuned; right shows our unsupervised Autoencoder + Isolation Forest trained strictly on normal traffic achieving up to 0.9973 ROC-AUC on unseen attack streams.",

        "s11_sec": "10. Explainable AI (XAI)",
        "s11_title": "Why Did the Model Flag This Flow? Mathematical XAI & Key Features",
        "s11_c_t": "Four Live Explanation Methods",
        "s11_c_b": [
            "Integrated Gradients (64 steps): Quantifies each feature's contribution with completeness error Δ = 0.00612.",
            "Exact TreeSHAP: Native non-approximate Shapley feature values for XGBoost and LightGBM.",
            "64-Channel Attention Weights: Shows which learned neural channels activated (mean 33.1 / 64 > 0.5).",
            "What-If Counterfactuals: Minimal physical changes needed for a flow to look normal (100% flip rate).",
            "Total Runtime: Full explanation bundle computed in 119.7 ms per flow."
        ],
        "n11": "Instead of black-box predictions, FlowGuard provides four live mathematical explanations verified by a 0.00612 Integrated Gradients error and 100% What-If flip success in 119.7 ms per flow.",

        "s12_sec": "11. RAG + Multi-LLM Decision Support",
        "s12_title": "Turning Technical Scores Into Clear Summaries With Local & Cloud LLMs",
        "s12_hdr": ["LLM Option", "Engine / Model", "Measured Time", "Data Privacy", "Intended Role"],
        "s12_rows": [
            ["Local Knowledge Base", "TF-IDF Retrieval + Summary", "2.6 – 3.2 ms", "100% Offline", "Instant deterministic summary without internet"],
            ["Local Ollama LLM", "On-Device qwen2.5:3b", "1.49 – 4.04 s", "Zero Data Shared", "Privacy-safe natural-language assistant"],
            ["Google Gemini API", "Gemini 3.x / 2.5 Flash-Lite", "Opt-In Cloud", "User API Key", "High-capacity cloud generation when enabled"],
        ],
        "s12_c1_t": "Structured Context Provided to the LLM",
        "s12_c1_b": [
            "Local TF-IDF retrieval matches relevant guidance from 12 reference documents (cosine similarity 0.181–0.215).",
            "Combines 8-model majority votes, top XAI drivers, What-If feature changes, and anomaly score.",
            "Strict provider selection ensures traffic metadata only goes to the backend chosen by the user."
        ],
        "s12_c2_t": "Clear Value for System Administrators",
        "s12_c2_b": [
            "Plain-language explanations easily understood by computer science engineers without deep security specialization.",
            "Concise summary of which traffic metrics deviated from normal behavior.",
            "Basic rate-limiting and access-control recommendations plus 1-click HTML summary report export."
        ],
        "n12": "Local TF-IDF retrieval grounds our on-device Ollama qwen2.5:3b model so administrators receive plain-language summaries and basic mitigation advice without sending data to external clouds.",

        "s13_sec": "12. Live Web Application",
        "s13_title": "React + Material UI Dashboard: Side-by-Side 8-Model Comparison",
        "s13_c_t": "Web Application Highlights",
        "s13_c_b": [
            "Built with FastAPI (Python) backend and React + Material UI (MUI) frontend.",
            "Full Light & Dark theme toggle with persistent Turkish / English language support.",
            "Upload any CSV or PCAP traffic file to benchmark all models side-by-side in one click.",
            "Live accuracy, F1 scores, model agreement, latency, and filterable flow table.",
            "One-click export of printable HTML analysis reports."
        ],
        "n13": "Here is the live FlowGuard AI React and Material UI overview screen, allowing users to upload CSV or PCAP files and compare all trained models immediately.",

        "s14_sec": "13. Live Web Application",
        "s14_title": "Interactive XAI Flow Inspector & Live PyTorch Model Studio",
        "s14_cap_l": "Flow Details: Local Ollama (qwen2.5:3b) Summary + XAI Factors + What-If Edits + Anomaly Score",
        "s14_cap_r": "Model Studio: Live Neural Architecture Diagram & 5 Feature-Group Weight Controls",
        "n14": "Left shows our Flow Inspector with live Ollama qwen2.5:3b output, XAI factors, What-If changes, and anomaly score; right shows our live PyTorch Model Studio with interactive weight sliders.",

        "s15_sec": "14. Limitations, Verification & Roadmap",
        "s15_title": "Project Limitations, Software Verification & Future Work",
        "s15_c1_t": "Known Limitations",
        "s15_c1_b": [
            "Distribution Shift: Moving to new network environments or partial schemas requires brief local retraining.",
            "Traffic Obfuscation: Deliberate packet padding or timing randomization requires future adversarial training.",
            "Decision-Support Scope: Analyzes uploaded captures and advises administrators without automatic blocking."
        ],
        "s15_c2_t": "Future Directions",
        "s15_c2_b": [
            "Live Traffic Capture: Add real-time network interface streaming alongside file upload.",
            "Hardware Acceleration: Export compact models to ONNX / GPU for high-volume institutional networks.",
            "Continuous Calibration: Automatically update normal-traffic anomaly baselines over time."
        ],
        "s15_kpis": [
            ("27 / 27 PASS", "Automated Software Tests", "Upload, 8 models, XAI, anomaly, Model Studio & RAG"),
            ("14 / 14 PASS", "Full System Audit", "API health, PCAP parsing, HTML report & live Ollama"),
            ("0 UI Errors", "Live Browser QA", "Light/Dark themes and TR/EN verified across all tabs"),
        ],
        "n15": "We openly acknowledge distribution shift and traffic obfuscation as future research areas, while backing the current platform with 27/27 automated tests, 14/14 audit checks, and zero-error browser QA.",

        "s16_title": "Conclusion & Key Takeaways",
        "s16_items": [
            ("1. High Accuracy Without Reading Payloads", "Using only 35 flow statistics on real CIC-IDS2017, XGBoost reached 99.41% W-F1 and our tuned custom neural network reached 98.10% W-F1."),
            ("2. Measurable Gains From Model Studio Tuning", "Adjusting feature weights, class weights, and architecture lifted SQL Injection F1 by +3.76 pp, BruteForce by +2.24 pp, and cut false alarms by 33%."),
            ("3. Multi-Dataset Rigor & Unsupervised Detection", "Our normal-only Autoencoder + Isolation Forest achieved 0.9973 ROC-AUC on cloud data and 0.9888 on novel unseen attack patterns."),
            ("4. Transparent & Private Decision Support", "Mathematical XAI (Δ=0.00612), 100% What-If flip rate, and local Ollama (qwen2.5:3b) make encrypted traffic analysis understandable and privacy-safe."),
        ],
        "s16_q1": "Thank You!  —  Questions, Discussion & Live Demonstration",
        "s16_q2": "Berk Han Tuğrul (26812608)  |  Ankara University Computer Engineering (M.Sc.)  |  Prof. Dr. Mehmet Serdar GÜZEL",
        "n16": "In summary, FlowGuard AI combines zero-payload multi-model classification, user-weighted custom neural networks, unsupervised anomaly detection, Explainable AI, and local LLM decision support in one open-source platform. Thank you for listening!",
    }


def create_presentation(output_path, lang="en"):
    c = get_slides_copy(lang)
    fig_dir = os.path.join(FIG_ROOT, lang)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 17

    # SLIDE 1: HERO COVER
    s1 = prs.slides.add_slide(blank)
    add_bg_rect(s1, prs, C_NAVY)
    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), prs.slide_height)
    acc.fill.solid()
    acc.fill.fore_color.rgb = C_SKY
    acc.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(0.95), Inches(6.5), Inches(0.42))
    badge.adjustments[0] = 0.5
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_NAVY_MID
    badge.line.color.rgb = C_SKY
    badge.line.width = Pt(1)
    pb = badge.text_frame.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    pb.text = c["cover_badge"]
    pb.font.name = "Calibri"
    pb.font.size = Pt(10.5)
    pb.font.bold = True
    pb.font.color.rgb = C_SKY

    tb1 = s1.shapes.add_textbox(Inches(0.95), Inches(1.62), Inches(11.4), Inches(2.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p_m = tf1.paragraphs[0]
    p_m.text = c["cover_title"]
    p_m.font.name = "Calibri"
    p_m.font.size = Pt(30)
    p_m.font.bold = True
    p_m.font.color.rgb = C_WHITE
    p_m.space_after = Pt(14)
    p_s = tf1.add_paragraph()
    p_s.text = c["cover_sub"]
    p_s.font.name = "Calibri"
    p_s.font.size = Pt(15.5)
    p_s.font.color.rgb = RGBColor(148, 163, 184)

    for idx, (c_top, c_sub) in enumerate(c["cover_chips"]):
        x = Inches(0.95 + idx * 2.92)
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(4.65), Inches(2.74), Inches(1.05))
        box.adjustments[0] = 0.12
        box.fill.solid()
        box.fill.fore_color.rgb = C_NAVY_MID
        box.line.color.rgb = RGBColor(51, 65, 85)
        box.line.width = Pt(1)
        tfc = box.text_frame
        tfc.word_wrap = True
        p1 = tfc.paragraphs[0]
        p1.text = c_top
        p1.font.name = "Calibri"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = C_SKY
        p2 = tfc.add_paragraph()
        p2.text = c_sub
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.2)
        p2.font.color.rgb = RGBColor(203, 213, 225)

    tb_ft = s1.shapes.add_textbox(Inches(0.95), Inches(6.05), Inches(11.4), Inches(0.95))
    tf_ft = tb_ft.text_frame
    tf_ft.word_wrap = True
    pf1 = tf_ft.paragraphs[0]
    pf1.text = c["cover_p1"]
    pf1.font.name = "Calibri"
    pf1.font.size = Pt(13)
    pf1.font.bold = True
    pf1.font.color.rgb = C_WHITE
    pf1.space_after = Pt(3)
    pf2 = tf_ft.add_paragraph()
    pf2.text = c["cover_p2"]
    pf2.font.name = "Calibri"
    pf2.font.size = Pt(11.5)
    pf2.font.color.rgb = RGBColor(148, 163, 184)
    set_notes(s1, c["n1"])

    # SLIDE 2: PRIMER — WEB ATTACKS OVERVIEW
    s0 = prs.slides.add_slide(blank)
    add_chrome(s0, prs, c["s0_sec"], c["s0_title"], 2, TOTAL, c["footer"])
    for i, ((kv, kl, ks), col) in enumerate(zip(c["s0_kpis"], [C_BLUE, C_TEAL, C_PURPLE])):
        add_kpi_tile(s0, Inches(0.65 + i * 4.10), Inches(1.26), Inches(3.82), Inches(1.12), kv, kl, ks, col)
    add_card(s0, Inches(0.65), Inches(2.60), Inches(5.88), Inches(4.22), c["s0_c1_t"], c["s0_c1_b"], accent=C_CORAL)
    add_card(s0, Inches(6.80), Inches(2.60), Inches(5.88), Inches(4.22), c["s0_c2_t"], c["s0_c2_b"], accent=C_BLUE)
    set_notes(s0, c["n0"])

    # SLIDE 3
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, prs, c["s2_sec"], c["s2_title"], 3, TOTAL, c["footer"])
    for i, ((kv, kl, ks), col) in enumerate(zip(c["s2_kpis"], [C_BLUE, C_TEAL, C_PURPLE])):
        add_kpi_tile(s2, Inches(0.65 + i * 4.10), Inches(1.26), Inches(3.82), Inches(1.12), kv, kl, ks, col)
    add_card(s2, Inches(0.65), Inches(2.60), Inches(5.88), Inches(4.22), c["s2_c1_t"], c["s2_c1_b"], accent=C_CORAL)
    add_card(s2, Inches(6.80), Inches(2.60), Inches(5.88), Inches(4.22), c["s2_c2_t"], c["s2_c2_b"], accent=C_BLUE)
    set_notes(s2, c["n2"])

    # SLIDE 3
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, prs, c["s3_sec"], c["s3_title"], 4, TOTAL, c["footer"])
    add_framed_image(s3, os.path.join(fig_dir, "fig1_system_architecture.png"), Inches(0.65), Inches(1.22), Inches(12.03), Inches(4.42))
    for i, ((kv, kl, ks), col) in enumerate(zip(c["s3_kpis"], [C_TEAL, C_BLUE, C_PURPLE])):
        add_kpi_tile(s3, Inches(0.65 + i * 4.10), Inches(5.84), Inches(3.82), Inches(1.04), kv, kl, ks, col)
    set_notes(s3, c["n3"])

    # SLIDE 4
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, prs, c["s4_sec"], c["s4_title"], 5, TOTAL, c["footer"])
    g_cols = [C_BLUE, C_CORAL, C_TEAL, C_AMBER, C_PURPLE]
    coords = [
        (Inches(0.65), Inches(1.28), Inches(3.82), Inches(2.45)),
        (Inches(4.75), Inches(1.28), Inches(3.82), Inches(2.45)),
        (Inches(8.85), Inches(1.28), Inches(3.83), Inches(2.45)),
        (Inches(0.65), Inches(3.94), Inches(5.88), Inches(2.45)),
        (Inches(6.80), Inches(3.94), Inches(5.88), Inches(2.45)),
    ]
    for (gt, gb), col, (x, y, w, h) in zip(c["s4_groups"], g_cols, coords):
        add_card(s4, x, y, w, h, gt, gb, accent=col, title_size=13, body_size=10.8)
    bn = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(6.52), Inches(12.03), Inches(0.42))
    bn.adjustments[0] = 0.2
    bn.fill.solid()
    bn.fill.fore_color.rgb = C_SOFT_BLUE
    bn.line.color.rgb = C_BLUE
    bn.line.width = Pt(0.8)
    pbn = bn.text_frame.paragraphs[0]
    pbn.alignment = PP_ALIGN.CENTER
    pbn.text = c["s4_banner"]
    pbn.font.name = "Calibri"
    pbn.font.size = Pt(10.2)
    pbn.font.bold = True
    pbn.font.color.rgb = C_NAVY
    set_notes(s4, c["n4"])

    # SLIDE 5
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, prs, c["s5_sec"], c["s5_title"], 6, TOTAL, c["footer"])
    b_cols = [C_NAVY, C_PINK, C_BLUE, C_PURPLE, C_TEAL]
    for idx, ((bt, bs), bc) in enumerate(zip(c["s5_blocks"], b_cols)):
        bx = Inches(0.65 + idx * 2.46)
        sh = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx, Inches(1.28), Inches(2.14), Inches(1.10))
        sh.adjustments[0] = 0.14
        sh.fill.solid()
        sh.fill.fore_color.rgb = bc
        sh.line.fill.background()
        tf = sh.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = bt
        p1.font.name = "Calibri"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = bs
        p2.font.name = "Calibri"
        p2.font.size = Pt(9.8)
        p2.font.color.rgb = RGBColor(226, 232, 240)
        if idx < len(b_cols) - 1:
            arr = s5.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, bx + Inches(2.18), Inches(1.70), Inches(0.24), Inches(0.26))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_MUTED
            arr.line.fill.background()
    add_card(s5, Inches(0.65), Inches(2.62), Inches(5.88), Inches(4.20), c["s5_c1_t"], c["s5_c1_b"], accent=C_PURPLE)
    add_card(s5, Inches(6.80), Inches(2.62), Inches(5.88), Inches(4.20), c["s5_c2_t"], c["s5_c2_b"], accent=C_PINK)
    set_notes(s5, c["n5"])

    # SLIDE 6
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, prs, c["s6_sec"], c["s6_title"], 7, TOTAL, c["footer"])
    t6 = s6.shapes.add_table(5, 5, Inches(0.65), Inches(1.32), Inches(12.03), Inches(3.22)).table
    for ci, w in enumerate([3.20, 1.45, 2.05, 1.40, 3.93]):
        t6.columns[ci].width = Inches(w)
    style_table(t6, c["s6_hdr"], c["s6_rows"], highlight_rows=[0], font_size=10.8)
    add_card(s6, Inches(0.65), Inches(4.78), Inches(5.88), Inches(2.05), c["s6_c1_t"], c["s6_c1_b"], accent=C_BLUE, title_size=12.5, body_size=10.5)
    add_card(s6, Inches(6.80), Inches(4.78), Inches(5.88), Inches(2.05), c["s6_c2_t"], c["s6_c2_b"], accent=C_TEAL, title_size=12.5, body_size=10.5)
    set_notes(s6, c["n6"])

    # SLIDE 7
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, prs, c["s7_sec"], c["s7_title"], 8, TOTAL, c["footer"])
    add_framed_image(s7, os.path.join(fig_dir, "fig2_cicids2017_benchmark.png"), Inches(0.65), Inches(1.20), Inches(12.03), Inches(4.36))
    for i, ((kv, kl, ks), col) in enumerate(zip(c["s7_kpis"], [C_BLUE, C_PINK, C_PURPLE, C_AMBER])):
        add_kpi_tile(s7, Inches(0.65 + i * 3.06), Inches(5.74), Inches(2.85), Inches(1.14), kv, kl, ks, col)
    set_notes(s7, c["n7"])

    # SLIDE 8
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, prs, c["s8_sec"], c["s8_title"], 9, TOTAL, c["footer"])
    add_framed_image(s8, os.path.join(fig_dir, "fig6_studio_default_vs_tuned.png"), Inches(0.65), Inches(1.20), Inches(12.03), Inches(3.75))
    add_card(s8, Inches(0.65), Inches(5.12), Inches(5.88), Inches(1.78), c["s8_c1_t"], c["s8_c1_b"], accent=C_BLUE, title_size=12.0, body_size=10.2)
    add_card(s8, Inches(6.80), Inches(5.12), Inches(5.88), Inches(1.78), c["s8_c2_t"], c["s8_c2_b"], accent=C_PINK, title_size=12.0, body_size=10.2)
    set_notes(s8, c["n8"])

    # SLIDE 9
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, prs, c["s9_sec"], c["s9_title"], 10, TOTAL, c["footer"])
    add_framed_image(s9, os.path.join(fig_dir, "fig3_cross_dataset_comparison.png"), Inches(0.65), Inches(1.20), Inches(12.03), Inches(4.32))
    add_card(s9, Inches(0.65), Inches(5.70), Inches(3.82), Inches(1.20), c["s9_c1_t"], c["s9_c1_b"], accent=C_BLUE, title_size=11.8, body_size=10.2)
    add_card(s9, Inches(4.75), Inches(5.70), Inches(3.82), Inches(1.20), c["s9_c2_t"], c["s9_c2_b"], accent=C_CORAL, title_size=11.8, body_size=10.2)
    add_card(s9, Inches(8.85), Inches(5.70), Inches(3.83), Inches(1.20), c["s9_c3_t"], c["s9_c3_b"], accent=C_PINK, title_size=11.8, body_size=10.2)
    set_notes(s9, c["n9"])

    # SLIDE 10
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, prs, c["s10_sec"], c["s10_title"], 11, TOTAL, c["footer"])
    add_framed_image(s10, os.path.join(fig_dir, "fig4_confusion_and_zeroday.png"), Inches(0.65), Inches(1.20), Inches(12.03), Inches(4.36))
    add_card(s10, Inches(0.65), Inches(5.72), Inches(5.88), Inches(1.18), c["s10_c1_t"], c["s10_c1_b"], accent=C_PINK, title_size=11.8, body_size=10.2)
    add_card(s10, Inches(6.80), Inches(5.72), Inches(5.88), Inches(1.18), c["s10_c2_t"], c["s10_c2_b"], accent=C_TEAL, title_size=11.8, body_size=10.2)
    set_notes(s10, c["n10"])

    # SLIDE 11
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, prs, c["s11_sec"], c["s11_title"], 12, TOTAL, c["footer"])
    add_framed_image(s11, os.path.join(fig_dir, "fig5_feature_importance.png"), Inches(0.65), Inches(1.30), Inches(6.95), Inches(5.40))
    add_card(s11, Inches(7.85), Inches(1.30), Inches(4.83), Inches(5.40), c["s11_c_t"], c["s11_c_b"], accent=C_PURPLE, title_size=13.5, body_size=11.0)
    set_notes(s11, c["n11"])

    # SLIDE 12
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, prs, c["s12_sec"], c["s12_title"], 13, TOTAL, c["footer"])
    t12 = s12.shapes.add_table(4, 5, Inches(0.65), Inches(1.30), Inches(12.03), Inches(2.50)).table
    for ci, w in enumerate([2.45, 2.65, 1.85, 1.85, 3.23]):
        t12.columns[ci].width = Inches(w)
    style_table(t12, c["s12_hdr"], c["s12_rows"], highlight_rows=[1], font_size=10.8)
    add_card(s12, Inches(0.65), Inches(4.06), Inches(5.88), Inches(2.74), c["s12_c1_t"], c["s12_c1_b"], accent=C_TEAL, title_size=12.8, body_size=10.8)
    add_card(s12, Inches(6.80), Inches(4.06), Inches(5.88), Inches(2.74), c["s12_c2_t"], c["s12_c2_b"], accent=C_BLUE, title_size=12.8, body_size=10.8)
    set_notes(s12, c["n12"])

    # SLIDE 13
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, prs, c["s13_sec"], c["s13_title"], 14, TOTAL, c["footer"])
    add_framed_image(s13, os.path.join(FIG_ROOT, "ui_overview_crop.png"), Inches(0.65), Inches(1.26), Inches(7.75), Inches(5.52))
    add_card(s13, Inches(8.65), Inches(1.26), Inches(4.03), Inches(5.52), c["s13_c_t"], c["s13_c_b"], accent=C_BLUE, title_size=13.5, body_size=11.0)
    set_notes(s13, c["n13"])

    # SLIDE 14
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, prs, c["s14_sec"], c["s14_title"], 15, TOTAL, c["footer"])
    add_framed_image(s14, os.path.join(FIG_ROOT, "ui_xai_crop.png"), Inches(0.65), Inches(1.24), Inches(5.75), Inches(5.12))
    tb_l = s14.shapes.add_textbox(Inches(0.65), Inches(6.48), Inches(5.75), Inches(0.42))
    p_l = tb_l.text_frame.paragraphs[0]
    p_l.alignment = PP_ALIGN.CENTER
    p_l.text = c["s14_cap_l"]
    p_l.font.name = "Calibri"
    p_l.font.size = Pt(9.8)
    p_l.font.bold = True
    p_l.font.color.rgb = C_NAVY

    add_framed_image(s14, os.path.join(FIG_ROOT, "ui_studio_crop.png"), Inches(6.65), Inches(1.24), Inches(6.03), Inches(5.12))
    tb_r = s14.shapes.add_textbox(Inches(6.65), Inches(6.48), Inches(6.03), Inches(0.42))
    p_r = tb_r.text_frame.paragraphs[0]
    p_r.alignment = PP_ALIGN.CENTER
    p_r.text = c["s14_cap_r"]
    p_r.font.name = "Calibri"
    p_r.font.size = Pt(9.8)
    p_r.font.bold = True
    p_r.font.color.rgb = C_NAVY
    set_notes(s14, c["n14"])

    # SLIDE 15
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, prs, c["s15_sec"], c["s15_title"], 16, TOTAL, c["footer"])
    add_card(s15, Inches(0.65), Inches(1.30), Inches(5.88), Inches(3.30), c["s15_c1_t"], c["s15_c1_b"], accent=C_AMBER)
    add_card(s15, Inches(6.80), Inches(1.30), Inches(5.88), Inches(3.30), c["s15_c2_t"], c["s15_c2_b"], accent=C_BLUE)
    for i, ((kv, kl, ks), col) in enumerate(zip(c["s15_kpis"], [C_TEAL, C_BLUE, C_PURPLE])):
        add_kpi_tile(s15, Inches(0.65 + i * 4.10), Inches(4.86), Inches(3.82), Inches(1.75), kv, kl, ks, col)
    set_notes(s15, c["n15"])

    # SLIDE 16
    s16 = prs.slides.add_slide(blank)
    add_bg_rect(s16, prs, C_NAVY)
    acc16 = s16.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), prs.slide_height)
    acc16.fill.solid()
    acc16.fill.fore_color.rgb = C_SKY
    acc16.line.fill.background()

    tb16 = s16.shapes.add_textbox(Inches(0.95), Inches(0.85), Inches(11.4), Inches(1.0))
    p16 = tb16.text_frame.paragraphs[0]
    p16.text = c["s16_title"]
    p16.font.name = "Calibri"
    p16.font.size = Pt(32)
    p16.font.bold = True
    p16.font.color.rgb = C_WHITE

    for idx, (ct, cb) in enumerate(c["s16_items"]):
        cy = Inches(1.98 + idx * 1.05)
        box = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), cy, Inches(11.4), Inches(0.88))
        box.adjustments[0] = 0.14
        box.fill.solid()
        box.fill.fore_color.rgb = C_NAVY_MID
        box.line.color.rgb = RGBColor(51, 65, 85)
        box.line.width = Pt(1)
        tfc = box.text_frame
        tfc.word_wrap = True
        p1 = tfc.paragraphs[0]
        p1.text = ct
        p1.font.name = "Calibri"
        p1.font.size = Pt(12.5)
        p1.font.bold = True
        p1.font.color.rgb = C_SKY
        p2 = tfc.add_paragraph()
        p2.text = cb
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.8)
        p2.font.color.rgb = RGBColor(226, 232, 240)

    tb_q = s16.shapes.add_textbox(Inches(0.95), Inches(6.28), Inches(11.4), Inches(0.88))
    tf_q = tb_q.text_frame
    tf_q.word_wrap = True
    pq = tf_q.paragraphs[0]
    pq.alignment = PP_ALIGN.CENTER
    pq.text = c["s16_q1"]
    pq.font.name = "Calibri"
    pq.font.size = Pt(17.5)
    pq.font.bold = True
    pq.font.color.rgb = C_WHITE
    pq2 = tf_q.add_paragraph()
    pq2.alignment = PP_ALIGN.CENTER
    pq2.text = c["s16_q2"]
    pq2.font.name = "Calibri"
    pq2.font.size = Pt(11)
    pq2.font.color.rgb = RGBColor(148, 163, 184)
    set_notes(s16, c["n16"])

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"Academic Presentation ({lang.upper()}) created at: {output_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    create_presentation(os.path.join(BASE_DIR, "docs", "FlowGuard_AI_Academic_Presentation.pptx"), lang="en")
    create_presentation(os.path.join(BASE_DIR, "docs", "FlowGuard_AI_Akademik_Sunum_TR.pptx"), lang="tr")
