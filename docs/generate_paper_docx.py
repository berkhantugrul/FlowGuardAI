"""
Bilingual (English + Natural Academic Turkish) IEEE Two-Column Paper Generator (.docx)
Written in clear Computer Science & Artificial Intelligence style (minimal security jargon)
for both:
  - docs/Encrypted_Traffic_DDoS_WebAttack_Detection_Paper.docx (English)
  - docs/Sifreli_Ag_Trafigi_DDoS_WebSaldiri_Tespiti_Makale_TR.docx (Turkish)
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_ROOT = os.path.join(BASE_DIR, "docs", "figures")


def set_section_columns(section, num_cols=2, space_twips=300):
    sectPr = section._sectPr
    for existing in sectPr.findall(qn("w:cols")):
        sectPr.remove(existing)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(space_twips))
    cols.set(qn("w:equalWidth"), "1")
    sectPr.append(cols)


def configure_margins(section):
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.56)
    section.left_margin = Inches(0.58)
    section.right_margin = Inches(0.58)


def set_cell_background(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=18, bottom=18, left=48, right=48):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("w:top", top), ("w:bottom", bottom), ("w:left", left), ("w:right", right)]:
        node = OxmlElement(m)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_ieee_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
        '<w:bottom w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="none"/>'
        '<w:right w:val="none"/>'
        '<w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_footer(section, footer_label):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(footer_label)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(7.8)
    r1.font.color.rgb = RGBColor(100, 116, 139)

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r_num = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "15")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "64748B")
    rPr.append(rFonts)
    rPr.append(sz)
    rPr.append(color)
    r_num.append(rPr)
    fld.append(r_num)
    p._p.append(fld)


def get_content(lang):
    if lang == "tr":
        return {
            "footer": "FlowGuard AI — IEEE Makalesi (Ankara Üniversitesi, 802600715151 Yapay Zeka)  |  Sayfa ",
            "title": (
                "Şifreli Ağ Trafiğinde İçeriğe Müdahale Etmeden Çok Modelli Sınıflandırma, "
                "Ağırlık Ayarlı Özel Sinir Ağları, Anomali Tespiti ve Dil Modeli Destekli Karar Sistemi"
            ),
            "author_l1": "Berk Han Tuğrul (26812608)\n",
            "author_l2": (
                "Ankara Üniversitesi, Bilgisayar Mühendisliği Bölümü (Tezli Yüksek Lisans), Ankara, Türkiye\n"
                "Ders: 802600715151 Yapay Zeka  |  Ders Sorumlusu: Prof. Dr. Mehmet Serdar GÜZEL"
            ),
            "abs_lbl": "Özet—",
            "abs_txt": (
                "İnternet trafiğinin büyük bölümü günümüzde HTTPS/TLS protokolleriyle şifrelenmektedir. Bu durum kullanıcı "
                "gizliliğini korusa da paket içeriğini okuyarak saldırı arayan klasik yöntemleri işlevsiz kılmaktadır. Bu "
                "çalışmada, şifreli ağ trafiğinin içeriğine hiç dokunmadan yalnızca bağlantı süresi, saniyedeki paket sayısı, "
                "paket boyutları ve temel TCP bayrakları gibi istatistiksel akış özetlerini inceleyen açık kaynaklı FlowGuard "
                "AI web platformu geliştirilmiştir. Sistem, farklı biçimlerdeki CSV kayıtlarını ve ham PCAP dosyalarını 35 "
                "standart özelliğe dönüştürür. Beş klasik makine öğrenmesi modeli ile özgün DeepFlowGuardNet derin ağının "
                "yanı sıra, araştırmacının özellik ağırlıklarını ve ağ yapısını değiştirebildiği Model Stüdyosu üzerinden iki "
                "özel PyTorch ağı (StudioFlowNet-Default ve StudioFlowNet-Tuned) eğitilerek karşılaştırılmıştır. Gerçek 60.143 "
                "kayıtlık Kaggle CIC-IDS2017 testinde XGBoost %99.41 ağırlıklı F1 (kayıt başına 0.0020 ms) başarımına ulaşırken, "
                "ağırlıkları ve mimarisi iyileştirilen StudioFlowNet-Tuned (%98.09 doğruluk, %97.47 makro F1) varsayılan özel "
                "modeli doğrulukta +1.02, SQL Enjeksiyonu F1 skorunda +3.76 ve parola deneme saldırılarında +2.24 puan geride "
                "bırakarak en başarılı sinir ağı olmuştur. CIC-DDoS2019 (%99.62 doğrudan aktarım F1), bulut tabanlı "
                "CSE-CIC-IDS2018 (%99.92 yeniden eğitim F1; 0.9973 denetimsiz anomali ROC-AUC) ve eksik sütunlu UNSW-NB15 "
                "(13/35 özellik; %81.23 doğruluk) deneyleri modellerin yeni ortamlara uyum sınırlarını ortaya koymaktadır. "
                "Ayrıca Integrated Gradients (Δ=0.00612), TreeSHAP ve karşıt senaryo ('normal olması için ne değişmeli?') "
                "çıktıları yerel TF-IDF bilgi erişimi ve yerel Ollama (qwen2.5:3b) dil modeliyle birleştirilerek sistem "
                "yöneticisine anlaşılır özet ve temel önlem önerileri sunulmaktadır."
            ),
            "kw_lbl": "Anahtar Kelimeler—",
            "kw_txt": (
                "Şifreli Ağ Trafiği, Makine Öğrenmesi, Derin Öğrenme, DDoS ve Web Saldırısı Tespiti, Ağırlık Ayarlı Sinir "
                "Ağları, Denetimsiz Anomali Tespiti (Autoencoder), Açıklanabilir Yapay Zeka (XAI), Büyük Dil Modelleri (LLM)."
            ),
            "s1_h": "I. GİRİŞ",
            "s1_p1": (
                "Günümüzde web uygulamaları ile kullanıcılar arasındaki iletişimin %95'inden fazlası HTTPS/TLS ile "
                "şifrelenmektedir. Şifreleme kişisel verileri korurken, geleneksel güvenlik yazılımlarının paket içeriğini "
                "okuyup zararlı metin veya komut aramasını engeller [1], [2]. Trafiğin şifresini ara sunucularda çözmek "
                "hem sistemleri yavaşlatır hem de veri gizliliği yasaları (KVKK, GDPR) açısından ciddi sorunlar doğurur. "
                "Buna karşın aşırı yük saldırıları (DDoS), otomatik parola denemeleri, port taramaları ve SQL Enjeksiyonu "
                "gibi web saldırıları şifreli bağlantıların içinde de belirgin istatistiksel izler bırakır."
            ),
            "s1_p2": (
                "Paket içeriğini okumadan yalnızca bağlantı süresi, paketler arası zaman farkları, paket boyutu dağılımları "
                "ve temel TCP bayraklarını incelemek bu soruna gizlilik dostu bir çözüm sunar [3]. Ancak bu alandaki yapay "
                "zeka uygulamalarının pratikte etkili olabilmesi için dört ihtiyacı birlikte karşılaması gerekir: farklı "
                "veri setlerindeki sütun yapılarının otomatik hizalanması, kara kutu model kararlarının anlaşılır biçimde "
                "açıklanması, eğitimde hiç görülmemiş yeni saldırı örüntülerinin yakalanması ve sayısal uyarıların sistem "
                "yöneticisinin kolayca yorumlayabileceği bir dille özetlenmesi."
            ),
            "s1_p3": (
                "Bu çalışmada söz konusu dört ihtiyacı tek bir açık kaynaklı web uygulamasında birleştiren FlowGuard AI "
                "geliştirilmiştir. Çalışmanın temel katkıları şunlardır: (1) dört gerçek Kaggle veri seti üzerinde beş hazır "
                "model, özgün DeepFlowGuardNet mimarisi ve Model Stüdyosu'ndan üretilen iki özel PyTorch ağı (varsayılan ve "
                "ayarlanmış) olmak üzere toplam 8 modelin kapsamlı karşılaştırması; (2) yalnızca normal trafik kayıtlarıyla "
                "eğitilen Autoencoder ve Isolation Forest tabanlı denetimsiz anomali dedektörü; (3) Integrated Gradients, "
                "TreeSHAP, dikkat ağırlıkları ve karşıt senaryo analiziyle açıklanabilir yapay zeka katmanı; (4) yerel "
                "TF-IDF bilgi erişimi ile kurum içinde çalışabilen Ollama ve bulut tabanlı Google Gemini karar destek asistanı."
            ),
            "s2_h": "II. İLGİLİ ÇALIŞMALAR",
            "s2_p1": (
                "Literatürde CIC-IDS2017 [1] ve UNSW-NB15 [3] gibi açık ağ trafiği veri setleri, içerik incelemesine gerek "
                "kalmadan yalnızca istatistiksel özetlerle saldırı türlerinin ayrılabildiğini göstermiştir. Anderson ve "
                "McGrew [4], modern TLS 1.3 trafiğinde de bağlantı meta verilerinin ayırt edici bilgi taşıdığını ortaya "
                "koymuştur. Tablosal verilerde XGBoost [5], LightGBM [6] ve Random Forest [7] yüksek doğruluk sunarken, "
                "Deep Packet [2] gibi derin öğrenme yöntemleri otomatik özellik çıkarımıyla öne çıkar. Dikkat (Attention) "
                "mekanizmaları [8] ve artık bağlantılar (Residual Networks) [9], derin ağların hangi özelliklere odaklanacağını "
                "öğrenmesini kolaylaştırır."
            ),
            "s2_p2": (
                "Sınıflandırıcıların eğitimde görmediği yeni saldırıları yakalayabilmek için yalnızca normal örneklerle "
                "eğitilen Isolation Forest [10] ve Autoencoder modelleri yaygın olarak kullanılır. Açıklanabilir Yapay Zeka "
                "(XAI) alanında ise Integrated Gradients [11], TreeSHAP [12] ve karşıt senaryo yöntemleri [13] bir modelin "
                "kararını hangi özelliklerin belirlediğini matematiksel olarak hesaplar. Yakın dönem çalışmalar [14], [15] "
                "bilgi erişimiyle desteklenen Büyük Dil Modellerinin (RAG + LLM) karmaşık kayıtları özetlemedeki başarısını "
                "göstermektedir. FlowGuard AI, bu dört yapay zeka bileşenini tek bir etkileşimli araçta bir araya getirir."
            ),
            "fig1_cap": (
                "Şekil 1. FlowGuard AI beş aşamalı sistem mimarisi: şifreli CSV/PCAP verileri 35 standart özelliğe dönüştürülür; "
                "8 sınıflandırma modeli, denetimsiz anomali tespiti ve açıklanabilir yapay zeka çıktıları dil modeli destekli "
                "web arayüzünde birleştirilir."
            ),
            "s3_h": "III. VERİ İŞLEME VE SİSTEM MİMARİSİ",
            "s3_p1": (
                "Şekil 1'de özetlenen mimaride ağ trafiği, kaynak/hedef adres ve port bilgisine göre gruplanan iki yönlü "
                "bağlantı akışları halinde ele alınır; paketlerin veri içeriği hiçbir aşamada okunmaz. Ham ağ kayıtları "
                "(.pcap/.pcapng) için paket başlıklarından bu özetleri çıkaran bir ayrıştırıcı entegre edilmiştir. Farklı "
                "veri setlerindeki sütun adı uyuşmazlıklarını (' Label', 'Attack Type', 'attack_cat') ve sıfıra bölme "
                "kaynaklı sonsuz değerleri gidermek için otomatik bir sütun eşleyici geliştirilmiştir. Tüm girdiler beş ana "
                "gruba ayrılan 35 standart özelliğe eşlenir: (1) Trafik Hızı (4 özellik: bayt/sn, paket/sn); (2) TCP "
                "Bayrakları (6 özellik: SYN, ACK, PSH, RST, FIN, URG); (3) Paket Boyutları (12 özellik: en küçük, en büyük, "
                "ortalama, standart sapma ve varyans); (4) Zamanlama ve Paket Aralıkları (7 özellik: bağlantı süresi ve "
                "paketler arası gecikme istatistikleri); (5) Port ve Trafik Dengesi (6 özellik: hedef port, paket sayıları, "
                "başlık boyutu ve indirme/yükleme oranı). Sonsuz değerler temizlendikten sonra eksik alanlar medyan ile "
                "tamamlanır ve veriler z-skoru yöntemiyle ölçeklenir."
            ),
            "s4_h": "IV. YAPAY ZEKA YÖNTEMLERİ",
            "s4a_h": "A. Özgün Derin Ağ (DeepFlowGuardNet) ve Model Stüdyosu",
            "s4a_p1": (
                "Beş hazır modelin (XGBoost, LightGBM, Random Forest, MLP ve Lojistik Regresyon) yanında tasarlanan "
                "DeepFlowGuardNet, 35 boyutlu giriş vektörünü iki 1D-Evrişim katmanı (1→32→64, çekirdek boyutu k=3), "
                "64 kanallı Squeeze-and-Excitation (SE) dikkat katmanı (daraltma oranı r=4) ve iki artık yoğun bloktan "
                "(64→128→64, LayerNorm, LeakyReLU) geçirir. Dikkat katmanı, her akışta hangi kanalın öne çıkacağını "
                "dinamik olarak belirler:"
            ),
            "s4a_p2": (
                "Kullanıcının model tasarımına doğrudan katılabilmesi için geliştirilen Model Stüdyosu'nda "
                "(CustomWeightedFlowNet) ise 35 giriş özelliği beş gruba ayrılır ve her gruba başlangıç ağırlığı (0.0×–3.0×) "
                "atanır (x_w = x ⊙ g). Ağırlıklandırılmış ham vektör (35) ile 1D-CNN dalının çıktısı (32) birleştirilerek "
                "67 boyutlu zengin bir temsil elde edilir ve SE-Dikkat ile iki artık bloktan geçirilir. Ağırlık ve mimari "
                "değişikliğinin etkisini ölçmek için aynı gerçek veri seti üzerinde iki özel model eğitilmiştir: "
                "(1) StudioFlowNet-Default (tüm grup ve sınıf ağırlıkları 1.0×, 128→64 gizli katman, ReLU, Xavier, Dropout "
                "0.20, 10 tur, 59.740 parametre) ve (2) StudioFlowNet-Tuned (en etkili gruplara yüksek başlangıç ağırlığı: "
                "Paket Boyutu 2.2×, Zamanlama 1.8×, Port/Denge 1.6×, TCP Bayrakları 1.4×, Hız 1.2×; nadir web saldırılarını "
                "kaçırmamak için SQL Enjeksiyonu 2.2× ve Parola Deneme 1.5× kayıp ağırlığı; genişletilmiş 256→128 GELU, "
                "Kaiming başlatma, Dropout 0.12, 20 tur, 189.212 parametre)."
            ),
            "s4b_h": "B. Denetimsiz Anomali Tespiti (Autoencoder + Isolation Forest)",
            "s4b_p1": (
                "Sınıflandırıcıların eğitimde hiç görmediği yeni saldırı türlerini yakalayabilmek için yalnızca 12.750 "
                "normal trafik kaydıyla eğitilen bir denetimsiz anomali modeli geliştirilmiştir (eğitim süresi 2.92 sn). "
                "PyTorch tabanlı Derin Autoencoder (35→24→12→6→12→24→35) normal trafiği sıkıştırıp yeniden kurmayı öğrenir "
                "(20 tur sonunda ortalama kare hata 1.123'ten 0.414'e iner). Bu yeniden kurma hatası, 200 ağaçlı Isolation "
                "Forest skoruyla [0, 100] aralığında birleştirilir (65 ve üzeri anomali kabul edilir):"
            ),
            "s4c_h": "C. Açıklanabilir Yapay Zeka (XAI) ve Dil Modeli Karar Desteği",
            "s4c_p1": (
                "Bir modelin bir kaydı neden şüpheli bulduğunu göstermek için dört matematiksel yöntem birlikte kullanılır: "
                "(1) DeepFlowGuardNet üzerinde 64 adımlı Integrated Gradients [11] (her özelliğin karar olasılığına katkısını "
                "hesaplar ve toplam katkı ile model olasılığı arasındaki fark Δ ile doğrulanır); (2) XGBoost ve LightGBM için "
                "kesin TreeSHAP [12]; (3) sinir ağının aktif dikkat kanalları; (4) 'Bu bağlantının normal sayılması için "
                "hangi değerler ne kadar değişmeli?' sorusunu yanıtlayan karşıt senaryo (What-If) optimizasyonu [13]."
            ),
            "s4c_p2": (
                "Üretilen bu teknik bulgular doğrudan ham sayılar halinde bırakılmaz. 12 kısa referans belgesini tarayan "
                "yerel bir TF-IDF bilgi erişim (RAG) motoru ilgili açıklamaları çeker; ardından seçilen dil modeline aktarır. "
                "Veri gizliliği için sistem yerel bilgisayarda çalışan Ollama (qwen2.5:3b) modelini destekler; istenirse "
                "Google Gemini API veya internet bağlantısı olmadan çalışan hızlı çevrimdışı özetleyici de seçilebilir."
            ),
            "s5_h": "V. VERİ SETLERİ VE DENEY DÜZENEĞİ",
            "s5_p1": (
                "Deneylerin tamamı sentetik örnekler yerine Kaggle üzerinden erişilen dört gerçek ağ trafiği veri setinde "
                "(toplam 3.97 milyon ham kayıt) gerçekleştirilmiştir (Tablo I). Ana 8-model kıyaslaması için 2.52 milyon "
                "satırlık cicids2017_cleaned.csv dosyasından dengeli biçimde 60.143 gerçek kayıt seçilmiş (20.000 Normal; "
                "10.000'er HTTP DDoS, SYN DDoS ve Port Taraması; 8.000 Parola Deneme; tüm 2.143 SQL Enjeksiyonu) ve %75 "
                "eğitim (45.107) / %25 test (15.036) olarak ayrılmıştır. Ardından tüm 8 model diğer üç gerçek veri setinde "
                "hem eğitilmiş haliyle doğrudan test edilmiş hem de hedef veride yeniden eğitilerek genelleme gücü ölçülmüştür."
            ),
            "t1_num": "TABLO I",
            "t1_sub": "Sekiz Modelin Değerlendirildiği Dört Gerçek Kaggle Ağ Trafiği Veri Seti",
            "t1_hdr": ["Veri Seti Dosyası", "Ham Kayıt", "Test Düzeni", "Eşleşen Öz.", "Sınıflar ve Deneydeki Amacı"],
            "t1_rows": [
                ["cicids2017_cleaned.csv (CIC-IDS2017)", "2.520.751", "60.143 (45k/15k)", "31 / 35", "6 sınıf — Ana 8-model eğitimi ve Model Stüdyosu testi"],
                ["Friday-Afternoon-DDos.csv (CIC-DDoS2019)", "225.745", "15.000 (11.2k/3.8k)", "35 / 35", "Normal, SYN DDoS — Tam sütunlu doğrudan aktarım testi"],
                ["02-16-2018.csv (CSE-CIC-IDS2018)", "1.048.575", "15.000 (11.2k/3.8k)", "33 / 35", "Normal, HTTP DDoS — Bulut ortamı dağılım değişimi testi"],
                ["UNSW_NB15_testing-set.csv (UNSW-NB15)", "175.341", "15.000 (11.2k/3.8k)", "13 / 35", "5 eşleşen sınıf — Eksik sütunlara (13/35) dayanıklılık testi"],
            ],
            "s6_h": "VI. DENEYSEL SONUÇLAR VE DEĞERLENDİRME",
            "s6a_h": "A. Gerçek CIC-IDS2017 Üzerinde 8 Modelin Karşılaştırılması",
            "s6a_p1": (
                "Tablo II ve Şekil 2, 15.036 gerçek test kaydı üzerinde 8 modelin performansını sunmaktadır. Ağaç tabanlı "
                "topluluk yöntemleri tablosal veride en yüksek doğruluğa ulaşmıştır (XGBoost %99.41 ağırlıklı F1, kayıt "
                "başına 0.0020 ms; LightGBM %99.39; Random Forest %99.22). Sinir ağları arasında ise Model Stüdyosu'nda "
                "ağırlıkları ve katman yapısı iyileştirilen StudioFlowNet-Tuned (%98.09 doğruluk, %98.10 ağırlıklı F1, "
                "%97.47 makro F1, 0.9988 ROC-AUC) hem varsayılan özel modeli (%97.08) hem MLP'yi (%96.93) hem de "
                "DeepFlowGuardNet'i (%95.78) geride bırakmıştır. Tüm modellerin kayıt başına 0.025 ms altında tahmin üretmesi "
                "gerçek zamanlı analiz için yeterli hıza ulaşıldığını göstermektedir."
            ),
            "t2_num": "TABLO II",
            "t2_sub": "Gerçek CIC-IDS2017 Test Kümesinde (n = 15.036) Sekiz Modelin Karşılaştırmalı Başarımı",
            "t2_hdr": ["Model", "Doğruluk", "Ağırlıklı F1", "Makro F1", "ROC-AUC", "Eğitim (sn)", "Süre (ms/kayıt)"],
            "t2_rows": [
                ["XGBoost", "%99.41", "%99.41", "%99.28", "0.9999", "1.17", "0.0020"],
                ["LightGBM", "%99.39", "%99.39", "%99.27", "0.9999", "1.00", "0.0054"],
                ["Random Forest", "%99.22", "%99.22", "%99.07", "0.9997", "0.63", "0.0241"],
                ["StudioFlowNet-Tuned (Model Stüdyosu — Ayarlı)", "%98.09", "%98.10", "%97.47", "0.9988", "18.90", "0.0032"],
                ["StudioFlowNet-Default (Model Stüdyosu — Varsayılan)", "%97.07", "%97.08", "%96.14", "0.9978", "10.84", "0.0023"],
                ["MLP (Çok Katmanlı Algılayıcı)", "%96.92", "%96.93", "%96.12", "0.9982", "4.11", "0.0007"],
                ["DeepFlowGuardNet (Özgün Model)", "%95.78", "%95.78", "%94.89", "0.9976", "27.83", "0.0039"],
                ["Lojistik Regresyon (Temel Model)", "%92.11", "%92.05", "%91.14", "0.9905", "1.12", "0.0001"],
            ],
            "fig2_cap": (
                "Şekil 2. Gerçek CIC-IDS2017 test kümesinde (n = 15.036): (a) 8 modelin Ağırlıklı ve Makro F1 skorları; "
                "(b) doğruluk ve tahmin süresi ilişkisi (StudioFlowNet-Tuned %98.09 doğruluk ile sinir ağları arasında birinci)."
            ),
            "s6b_h": "B. Model Stüdyosu Karşılaştırması: Varsayılan ve Ayarlı Model",
            "s6b_p1": (
                "Şekil 3, Model Stüdyosu'nda özellik ağırlıklarını, sınıf kayıp ağırlıklarını ve ağ yapısını değiştirmenin "
                "ölçülebilir katkısını göstermektedir. Varsayılan modelden ayarlı modele geçildiğinde: (1) genel doğruluk "
                "+1.02 puan (%97.07'den %98.09'a), Makro F1 ise +1.33 puan (%96.14'ten %97.47'ye) yükselmiştir; (2) veri "
                "setindeki en küçük sınıf olan SQL Enjeksiyonu F1 skoru %89.10'dan %92.86'ya (+3.76 puan, yakalama oranı "
                "%97.01) ve Parola Deneme F1 skoru %95.21'den %97.45'e (+2.24 puan) çıkmıştır; (3) normal trafiğin yanlışlıkla "
                "saldırı sayıldığı hatalı alarm sayısı 303'ten 202'ye (%33 azalma) düşmüştür. Eğitim sırasında geri yayılım "
                "algoritmasının her iki modelde de Trafik Hızı (+0.088/+0.099) ve Zamanlama (+0.052/+0.035) ağırlıklarını "
                "artırıp seyrek TCP bayrak ağırlıklarını (-0.045/-0.041) azalttığı gözlenmiştir."
            ),
            "fig3_cap": (
                "Şekil 3. Model Stüdyosu kıyaslaması (Varsayılan vs. Ayarlı): (a) eğitim doğrulama eğrileri; (b) sınıf bazlı "
                "F1 artışı (SQL Enjeksiyonu +3.76, Parola Deneme +2.24 puan); (c) başlangıç ve eğitim sonrası öğrenilen grup ağırlıkları."
            ),
            "s6c_h": "C. Farklı Veri Setlerine Genelleme ve Denetimsiz Anomali Sonuçları",
            "s6c_p1": (
                "Tablo III ve Şekil 4, modellerin başka ağ ortamlarına aktarıldığında nasıl davrandığını özetler. Sütunları "
                "tam örtüşen CIC-DDoS2019'da ağaç modelleri hiç yeniden eğitilmeden %99.62 F1 başarımı göstermiştir. Buna "
                "karşılık bulut ortamında toplanan CSE-CIC-IDS2018 ve 22 sütunu eksik olan UNSW-NB15 veri setlerinde doğrudan "
                "aktarım başarısı düşmüştür; özellikle CIC-IDS2017'ye güçlü biçimde uzmanlaşan StudioFlowNet-Tuned modelinde "
                "makine öğrenmesinde klasik 'uzmanlaşma–genelleme dengesi' gözlenmiştir. Hedef veride yalnızca ~5 saniyelik "
                "yeniden eğitim uygulandığında ise StudioFlowNet-Tuned CIC-DDoS2019'da %99.89, CSE-CIC-IDS2018'de %99.87 "
                "(0.9996 AUC) ve UNSW-NB15'te %78.96 doğrulukla (Varsayılan modelden +1.73 puan yüksek) tüm sinir ağlarını geçmiştir."
            ),
            "s6c_p2": (
                "Şekil 5(a) StudioFlowNet-Tuned modelinin karışıklık matrisini, Şekil 5(b) ise yalnızca normal verilerle "
                "eğitilen denetimsiz anomali dedektörünün sonuçlarını göstermektedir. Hiçbir saldırı etiketi kullanmadan "
                "eğitilen Autoencoder + Isolation Forest modeli, daha önce görülmemiş saldırı örüntülerinde 1.0000 AE / "
                "0.9888 Hibrit ROC-AUC (%100 yakalama), CSE-CIC-IDS2018'de ise 0.9973 Hibrit ROC-AUC elde etmiştir."
            ),
            "t3_num": "TABLO III",
            "t3_sub": "Dört Gerçek Kaggle Veri Setinde Doğrudan Test, Yeniden Eğitim ve Denetimsiz Anomali Başarımı",
            "t3_hdr": ["Veri Seti", "Eşleşen", "En İyi Doğrudan Test", "En İyi Yeniden Eğitim", "Stüdyo (Vars. / Ayarlı)", "Anomali ROC-AUC"],
            "t3_rows": [
                ["CIC-IDS2017 (15.5k)", "31 / 35", "%98.29 / %99.33 (LGBM)", "%99.51 (XGBoost)", "%96.00 / %96.51", "0.852 AE / 0.828 Hib."],
                ["CIC-DDoS2019", "35 / 35", "%99.44 / %99.62 (RF/XGB/LGBM)", "%99.95 (LGBM/MLP)", "%99.89 / %99.89", "0.846 AE / 0.795 Hib."],
                ["CSE-CIC-IDS2018 (Bulut)", "33 / 35", "%83.98 (LR) / %66.57 (LGBM)", "%99.92 (RF/XGB/LGBM)", "%99.89 / %99.87 (0.9996)", "0.995 AE / 0.997 Hib."],
                ["UNSW-NB15", "13 / 35", "%61.36 (LR) / %58.79 (LGBM)", "%79.72 (RF) / %79.68 (XGB)", "%75.73 / %76.91 (%78.96 Acc)", "0.808 AE / 0.764 Hib."],
            ],
            "fig4_cap": (
                "Şekil 4. Dört gerçek Kaggle veri setinde 8 modelin karşılaştırması: (a) eğitilmiş modellerin yeni veride "
                "doğrudan testi; (b) hedef veride yeniden eğitim sonrası ağırlıklı F1 (StudioFlowNet-Tuned UNSW-NB15'te sinir ağları birincisi)."
            ),
            "fig5_cap": (
                "Şekil 5. (a) StudioFlowNet-Tuned karışıklık matrisi (15.036 CIC-IDS2017 test kaydı); (b) yalnızca normal "
                "verilerle eğitilen Autoencoder + Isolation Forest anomali dedektörünün beş test senaryosundaki ROC-AUC başarımı."
            ),
            "s6d_h": "D. Açıklanabilir Yapay Zeka (XAI) ve Dil Modeli Süre Ölçümleri",
            "s6d_p1": (
                "Tablo IV, açıklama ve dil modeli katmanlarının çalışma sürelerini göstermektedir. CIC-IDS2017 üzerinde "
                "Integrated Gradients tamlık hatası Δ = 0.00612 gibi oldukça düşük bir değerde kalmış, aktif dikkat kanalı "
                "33.1/64 ve karşıt senaryo başarısı %100.0 (ortalama 119.7 ms/kayıt) olarak ölçülmüştür. Yerel TF-IDF bilgi "
                "erişimi 2.6–3.2 ms sürerken, yerel Ollama (qwen2.5:3b) modeli dört veri setinin tamamında veri gizliliğini "
                "koruyarak 1.49–4.04 sn aralığında anlaşılır özet ve temel savunma önerisi üretmiştir."
            ),
            "t4_num": "TABLO IV",
            "t4_sub": "Açıklanabilir Yapay Zeka Doğruluğu ve Dil Modeli Sağlayıcı Çalışma Süreleri",
            "t4_hdr": ["Bileşen / Sağlayıcı", "Kapsam", "Temel Ölçüm", "Çalışma Süresi", "Temel Avantaj"],
            "t4_rows": [
                ["Integrated Gradients (m=64)", "CIC-IDS2017 (DeepFlowGuardNet)", "Tamlık Hatası Δ = 0.00612", "119.7 ms / kayıt (tam XAI)", "Matematiksel özellik katkısı"],
                ["Dikkat + Karşıt Senaryo", "CIC-IDS2017 (What-If Analizi)", "33.1/64 kanal | %100 başarı (L1=0.21)", "119.7 ms içinde", "Somut 'ne değişmeli?' cevabı"],
                ["Yerel TF-IDF Bilgi Erişimi", "4 Veri Seti (12 kılavuz belgesi)", "Kosinüs Benzerliği: 0.181–0.215", "2.6 – 3.2 ms / sorgu", "İnternetsiz anında özet"],
                ["Yerel Ollama Dil Modeli", "Yerel qwen2.5:3b (4/4 başarılı)", "Bilgi tabanı destekli Türkçe/İng. özet", "1.49 – 4.04 sn", "Veriler bilgisayardan çıkmaz"],
                ["Bulut Google Gemini", "Gemini 3.x / 2.5 Flash-Lite", "Otomatik model seçimi + hızlı mod", "İsteğe bağlı API", "Yüksek dil üretim kapasitesi"],
            ],
            "s7_h": "VII. KISITLAR VE GELECEK ÇALIŞMALAR",
            "s7_p1": (
                "Dört veri setindeki sonuçlar sistemin geliştirilebilecek yönlerini açıkça göstermektedir: (1) farklı ağ "
                "ortamlarına geçişte veya eksik sütunlu veri setlerinde modellerin kısa bir yerel yeniden eğitime veya "
                "denetimsiz kalibrasyona gereksinimi vardır; (2) saldırganların paket boyutlarını ve zamanlamasını yapay "
                "olarak değiştirme girişimlerine karşı gelecekte daha dayanıklı eğitim yöntemleri eklenmelidir; (3) şu an "
                "yüklenen CSV/PCAP dosyaları üzerinde karar desteği sunan sistemin ileride canlı ağ arayüzlerinden gerçek "
                "zamanlı akış okuyacak biçimde genişletilmesi planlanmaktadır."
            ),
            "s8_h": "VIII. SONUÇ",
            "s8_p1": (
                "Bu çalışmada şifreli ağ trafiğini içeriğe müdahale etmeden analiz eden FlowGuard AI platformu tasarlanmış "
                "ve dört gerçek Kaggle veri seti (3.97 milyon ham kayıt) üzerinde 8 modelle kapsamlı biçimde değerlendirilmiştir. "
                "CIC-IDS2017 testinde XGBoost %99.41 ağırlıklı F1 elde ederken, Model Stüdyosu'nda ağırlık ve mimari ayarlarıyla "
                "iyileştirilen StudioFlowNet-Tuned (%98.09 doğruluk, SQL Enjeksiyonu F1 +%3.76) tüm sinir ağlarını geride "
                "bırakmıştır. Yalnızca normal veriyle eğitilen anomali dedektörü (0.9973 bulut ROC-AUC), matematiksel "
                "açıklanabilirlik (Δ=0.00612) ve yerel Ollama (qwen2.5:3b) destekli karar mekanizması sayesinde, karmaşık "
                "ağ kayıtları sistem yöneticilerinin kolayca anlayıp değerlendirebileceği güvenilir bir yapıya kavuşturulmuştur."
            ),
            "ref_h": "KAYNAKÇA",
        }

    # ENGLISH VERSION (Clean Computer Science & AI Focus, Minimal Security Jargon)
    return {
        "footer": "FlowGuard AI — IEEE Conference Paper (Ankara University, 802600715151 Artificial Intelligence)  |  Page ",
        "title": (
            "Privacy-Preserving Encrypted Network Traffic Classification Combining "
            "Multi-Model Machine Learning, Feature-Weighted Neural Networks, "
            "Unsupervised Anomaly Detection, Explainable AI, and Local LLMs"
        ),
        "author_l1": "Berk Han Tuğrul (26812608)\n",
        "author_l2": (
            "Department of Computer Engineering (M.Sc. with Thesis), Ankara University, Ankara, Türkiye\n"
            "Course: 802600715151 Artificial Intelligence (Yapay Zeka)  |  Instructor: Prof. Dr. Mehmet Serdar GÜZEL"
        ),
        "abs_lbl": "Abstract—",
        "abs_txt": (
            "Modern web communication is predominantly encrypted via HTTPS/TLS. While encryption protects user privacy, "
            "it prevents traditional inspection systems from reading packet contents, and decrypting traffic on intermediate "
            "servers introduces latency and legal privacy concerns. This paper presents FlowGuard AI, an open-source "
            "Artificial Intelligence web platform that detects web attacks (SQL Injection, credential brute-force), port "
            "scans, and high-volume DDoS attacks strictly from statistical connection metadata—such as duration, packet "
            "rates, packet-size moments, and basic TCP flags—without inspecting packet payloads. An automatic schema mapper "
            "aligns diverse CSV logs and raw PCAP files into 35 standard features organized into five intuitive groups. "
            "Alongside five standard machine learning models and our custom DeepFlowGuardNet network, we introduce Model "
            "Studio (CustomWeightedFlowNet) and systematically compare two PyTorch models: StudioFlowNet-Default (uniform "
            "1.0x weights, 128->64 ReLU) and StudioFlowNet-Tuned (domain-prioritized weights 1.2x–2.2x, minority-class loss "
            "weights, 256->128 GELU). On 60,143 real Kaggle CIC-IDS2017 flows, XGBoost achieves 99.41% weighted F1 "
            "(0.0020 ms/flow), while StudioFlowNet-Tuned reaches 98.09% accuracy and 97.47% macro F1 (0.9988 ROC-AUC)—"
            "outperforming StudioFlowNet-Default by +1.02 pp accuracy, +3.76 pp SQLi F1, and +2.24 pp BruteForce F1 to "
            "rank first among all neural models. Benchmarks across CIC-DDoS2019 (99.62% direct-transfer F1), cloud-based "
            "CSE-CIC-IDS2018 (99.92% retrained F1; 0.9973 normal-only anomaly ROC-AUC), and partial-schema UNSW-NB15 "
            "(13/35 features; 81.23% accuracy) quantify cross-dataset generalization limits. Finally, Integrated Gradients "
            "(Delta = 0.00612), TreeSHAP, and What-If counterfactuals (100% flip rate) feed local TF-IDF retrieval and "
            "on-premises Ollama (qwen2.5:3b) to produce clear summaries and basic mitigation advice without external data sharing."
        ),
        "kw_lbl": "Index Terms—",
        "kw_txt": (
            "Encrypted Network Traffic, Machine Learning, Deep Learning, DDoS and Web Attack Detection, Feature-Weighted "
            "Neural Networks, Unsupervised Autoencoder, Explainable AI (XAI), Local Large Language Models (LLM)."
        ),
        "s1_h": "I. INTRODUCTION",
        "s1_p1": (
            "Over 95% of modern web traffic is encrypted using HTTPS and TLS. While encryption protects user confidentiality, "
            "it prevents traditional security software from reading packet payloads to search for malicious strings [1], [2]. "
            "Decrypting encrypted traffic at intermediate proxies degrades throughput and conflicts with data-protection "
            "regulations such as GDPR and KVKK. Nevertheless, high-volume Denial-of-Service (DDoS) floods, automated "
            "password brute-force attempts, port scans, and SQL Injection (SQLi) attacks still leave measurable statistical "
            "patterns in encrypted connection metadata."
        ),
        "s1_p2": (
            "Flow-based machine learning offers a privacy-preserving alternative by analyzing only connection duration, "
            "packet inter-arrival gaps, packet-size distributions, and basic TCP flags [3]. To be practically useful to "
            "system administrators and computer scientists, however, an AI platform must solve four core challenges together: "
            "(1) aligning inconsistent column schemas across real datasets and packet captures; (2) explaining black-box "
            "model predictions transparently; (3) flagging novel attack patterns never seen during supervised training; "
            "and (4) translating numerical scores into plain-language summaries and practical defense suggestions."
        ),
        "s1_p3": (
            "This paper introduces FlowGuard AI, an open-source web platform uniting these four capabilities. Our main "
            "contributions are: (1) a comprehensive 8-model evaluation across four real Kaggle datasets comparing five "
            "standard classifiers, our DeepFlowGuardNet self-model, and two Custom Model Studio PyTorch networks "
            "(StudioFlowNet-Default vs. StudioFlowNet-Tuned); (2) an unsupervised anomaly detector (Autoencoder + "
            "Isolation Forest) trained strictly on normal traffic; (3) a mathematical Explainable AI (XAI) layer combining "
            "Integrated Gradients, TreeSHAP, attention weights, and What-If counterfactual analysis; and (4) a local "
            "TF-IDF retrieval and multi-LLM assistant supporting local Ollama (qwen2.5:3b), cloud Google Gemini, and an "
            "offline fallback."
        ),
        "s2_h": "II. RELATED WORK",
        "s2_p1": (
            "Public benchmarks such as CIC-IDS2017 [1] and UNSW-NB15 [3] established that statistical flow summaries "
            "reliably separate normal connections from major attack families without reading payloads. Anderson and "
            "McGrew [4] showed that encrypted TLS metadata preserves strong discriminative signals. For tabular flow data, "
            "tree ensembles—XGBoost [5], LightGBM [6], and Random Forest [7]—provide strong baselines, while deep networks "
            "such as Deep Packet [2] learn representations directly from traffic features. Attention mechanisms [8] and "
            "residual connections [9] further improve deep learning stability and feature selection."
        ),
        "s2_p2": (
            "Because supervised classifiers only recognize known categories, unsupervised Isolation Forests [10] and "
            "autoencoders trained solely on normal data are widely used to detect unfamiliar patterns. In Explainable AI "
            "(XAI), Integrated Gradients [11], exact TreeSHAP [12], and counterfactual ('What-If') explanations [13] "
            "quantify how individual features drive predictions. Recent studies [14], [15] demonstrate that combining "
            "retrieval-augmented generation (RAG) with Large Language Models (LLMs) makes complex logs far easier to "
            "interpret. FlowGuard AI integrates all four AI paradigms into a single interactive open-source platform."
        ),
        "fig1_cap": (
            "Fig. 1. Five-stage architecture of FlowGuard AI: encrypted CSV/PCAP inputs are aligned into 35 standard "
            "features feeding three parallel AI modules (8-model classification + Model Studio, unsupervised anomaly "
            "detection, and Explainable AI), connected to a local RAG + LLM decision-support web interface."
        ),
        "s3_h": "III. DATA PROCESSING & SYSTEM ARCHITECTURE",
        "s3_p1": (
            "In FlowGuard AI (Fig. 1), network traffic is grouped into bidirectional flows defined by source/destination "
            "addresses, ports, and protocol; encrypted packet contents are never read. For raw packet captures (.pcap/"
            ".pcapng), a built-in parser computes bidirectional statistics directly from packet headers. Because real CSV "
            "datasets use inconsistent column names (e.g., ' Label', 'Attack Type', 'attack_cat') and often contain "
            "infinite values from zero-duration flows, an automatic schema mapper aligns heterogeneous inputs into 35 "
            "standard features organized into five intuitive groups: (1) Traffic Speed (4 features: bytes/s, packets/s); "
            "(2) TCP Flags (6 features: SYN, ACK, PSH, RST, FIN, URG); (3) Packet Sizes (12 features: min, max, mean, "
            "std, total bytes, variance); (4) Timing & Gaps (7 features: flow duration and inter-arrival gap statistics); "
            "and (5) Port & Balance (6 features: destination port, packet counts, header lengths, download/upload ratio). "
            "Infinite values are scrubbed before median imputation, followed by z-score normalization fitted only on training data."
        ),
        "s4_h": "IV. ARTIFICIAL INTELLIGENCE METHODOLOGY",
        "s4a_h": "A. DeepFlowGuardNet and Custom Model Studio (2 Custom Networks)",
        "s4a_p1": (
            "Alongside five standard models (XGBoost, LightGBM, Random Forest, MLP, Logistic Regression), our custom "
            "DeepFlowGuardNet passes the standardized 35-feature vector through two 1D-Convolutional layers (1->32->64, "
            "k=3), a 64-channel Squeeze-and-Excitation (SE) attention layer (r=4), and two Residual Dense blocks "
            "(64->128->64, LayerNorm, LeakyReLU). The attention layer dynamically weights channels for each flow:"
        ),
        "s4a_p2": (
            "To let users participate directly in neural network design, Custom Model Studio (CustomWeightedFlowNet) "
            "applies an explicit learnable weight gate g in [0, 3]^35 initialized from the five feature groups "
            "(x_w = x ⊙ g), concatenates the weighted vector (35) with a 1D-CNN branch (32) into 67 features, and feeds "
            "SE-Attention plus two configurable residual blocks. We systematically compare two studio models on the exact "
            "real CIC-IDS2017 split: (1) StudioFlowNet-Default (uniform 1.0x feature/class weights, 128->64, ReLU, Xavier, "
            "Dropout 0.20, 10 epochs, 59,740 params) and (2) StudioFlowNet-Tuned (prioritized group weights: Packet Sizes "
            "2.2x, Timing 1.8x, Port/Balance 1.6x, TCP Flags 1.4x, Speed 1.2x; minority loss weights SQLi 2.2x and "
            "BruteForce 1.5x; wider 256->128 GELU, Kaiming init, Dropout 0.12, lr=0.0015, batch 256, 20 epochs, 189,212 params)."
        ),
        "s4b_h": "B. Unsupervised Anomaly Detection (Autoencoder + Isolation Forest)",
        "s4b_p1": (
            "To flag unfamiliar attack patterns absent from labeled training data, our unsupervised detector trains "
            "strictly on 12,750 normal flows (2.92 s). A PyTorch Deep Autoencoder (35->24->12->6->12->24->35) learns to "
            "reconstruct normal connections (MSE drops from 1.123 to 0.414 over 20 epochs) and is combined with a "
            "200-tree Isolation Forest calibrated to [0, 100] (threshold >= 65.0):"
        ),
        "s4c_h": "C. Explainable AI (XAI) & Local RAG-LLM Decision Support",
        "s4c_p1": (
            "Rather than leaving predictions as black-box probabilities, FlowGuard computes four live explanations per "
            "flow: (1) 64-step PyTorch Integrated Gradients [11] on DeepFlowGuardNet (verified via completeness error "
            "Delta); (2) native C++ Exact TreeSHAP [12] for XGBoost/LightGBM; (3) active 64-channel attention weights; "
            "and (4) Wachter What-If counterfactual optimization [13] showing the smallest physical feature adjustments "
            "needed for a suspicious connection to look normal."
        ),
        "s4c_p2": (
            "A local TF-IDF retrieval engine indexes 12 concise reference guides and injects matched snippets together "
            "with 8-model consensus votes, XAI drivers, and anomaly scores into a flexible LLM router. To preserve data "
            "privacy, users can run local Ollama (qwen2.5:3b) on their own machine with zero external data transfer, or "
            "optionally switch to cloud Google Gemini (3.x/2.5 Flash-Lite) or an instant offline synthesizer."
        ),
        "s5_h": "V. DATASETS & EXPERIMENTAL PROTOCOL",
        "s5_p1": (
            "All experiments were executed from scratch on four real public Kaggle traffic datasets totaling 3.97 million "
            "raw records (Table I). For the primary 8-model benchmark, 60,143 stratified real flows were sampled from "
            "cicids2017_cleaned.csv (20,000 Normal; 10,000 each of HTTP Flood, SYN Flood, and PortScan; 8,000 BruteForce; "
            "all 2,143 SQLi) and split 75%/25% (45,107 train / 15,036 held-out test). All 8 models were then evaluated "
            "across the other three datasets both directly (without retraining) and after local 75/25 retraining."
        ),
        "t1_num": "TABLE I",
        "t1_sub": "Four Real Kaggle Network Traffic Datasets Evaluated Across All Eight Models",
        "t1_hdr": ["Dataset File", "Raw Rows", "Eval. Split", "Mapped Feat.", "Classes & Experimental Role"],
        "t1_rows": [
            ["cicids2017_cleaned.csv (CIC-IDS2017)", "2,520,751", "60,143 (45k/15k)", "31 / 35", "6 classes — Primary 8-model & Model Studio comparison"],
            ["Friday-Afternoon-DDos.csv (CIC-DDoS2019)", "225,745", "15,000 (11.2k/3.8k)", "35 / 35", "Normal, SYN Flood — Full-schema direct transfer test"],
            ["02-16-2018.csv (CSE-CIC-IDS2018)", "1,048,575", "15,000 (11.2k/3.8k)", "33 / 35", "Normal, HTTP Flood — Cloud environment shift test"],
            ["UNSW_NB15_testing-set.csv (UNSW-NB15)", "175,341", "15,000 (11.2k/3.8k)", "13 / 35", "5 mapped classes — Missing-columns (13/35) stress test"],
        ],
        "s6_h": "VI. EXPERIMENTAL RESULTS & DISCUSSION",
        "s6a_h": "A. Eight-Model Comparison on Real CIC-IDS2017",
        "s6a_p1": (
            "Table II and Fig. 2 compare all 8 models on the 15,036 held-out real CIC-IDS2017 test flows. Tree ensembles "
            "achieve the highest tabular accuracy (XGBoost 99.41% W-F1 at 0.0020 ms/flow; LightGBM 99.39%; Random Forest "
            "99.22%). Among neural architectures, our tuned Model Studio network StudioFlowNet-Tuned reaches 98.09% "
            "accuracy, 98.10% weighted F1, and 97.47% macro F1 (0.9988 ROC-AUC, 0.0032 ms/flow)—outperforming "
            "StudioFlowNet-Default (97.08%), MLP (96.93%), DeepFlowGuardNet (95.78%), and Logistic Regression (92.05%). "
            "Every model runs below 0.025 ms/flow, confirming real-time scalability on standard CPU hardware."
        ),
        "t2_num": "TABLE II",
        "t2_sub": "Eight-Model Benchmark on Held-Out Real Kaggle CIC-IDS2017 Test Set (n = 15,036)",
        "t2_hdr": ["Model Architecture", "Accuracy", "Weighted F1", "Macro F1", "ROC-AUC", "Train (s)", "Time (ms/flow)"],
        "t2_rows": [
            ["XGBoost", "99.41%", "99.41%", "99.28%", "0.9999", "1.17", "0.0020"],
            ["LightGBM", "99.39%", "99.39%", "99.27%", "0.9999", "1.00", "0.0054"],
            ["Random Forest", "99.22%", "99.22%", "99.07%", "0.9997", "0.63", "0.0241"],
            ["StudioFlowNet-Tuned (Model Studio — Tuned)", "98.09%", "98.10%", "97.47%", "0.9988", "18.90", "0.0032"],
            ["StudioFlowNet-Default (Model Studio — Default)", "97.07%", "97.08%", "96.14%", "0.9978", "10.84", "0.0023"],
            ["MLP (Multi-Layer Perceptron)", "96.92%", "96.93%", "96.12%", "0.9982", "4.11", "0.0007"],
            ["DeepFlowGuardNet (Self-Model)", "95.78%", "95.78%", "94.89%", "0.9976", "27.83", "0.0039"],
            ["Logistic Regression (Baseline)", "92.11%", "92.05%", "91.14%", "0.9905", "1.12", "0.0001"],
        ],
        "fig2_cap": (
            "Fig. 2. Real Kaggle CIC-IDS2017 held-out test set (n = 15,036): (a) Weighted vs. Macro F1 across all 8 "
            "models; (b) Accuracy vs. prediction time (StudioFlowNet-Tuned leads all neural models at 98.09% accuracy)."
        ),
        "s6b_h": "B. Model Studio Comparison: Default vs. Tuned Network",
        "s6b_p1": (
            "Fig. 3 isolates the effect of modifying feature-group weights, class loss weights, and architecture inside "
            "Model Studio. Compared to StudioFlowNet-Default, StudioFlowNet-Tuned achieves: (1) +1.02 pp overall accuracy "
            "(97.07%->98.09%) and +1.33 pp macro F1 (96.14%->97.47%); (2) major improvements on rare web attacks—SQLi F1 "
            "climbs from 89.10% to 92.86% (+3.76 pp, 97.01% recall) and BruteForce F1 rises from 95.21% to 97.45% "
            "(+2.24 pp); and (3) a 33% reduction in false alarms on normal traffic (303->202 out of 5,000). During "
            "backpropagation, both models consistently increased Speed (+0.088/+0.099) and Timing (+0.052/+0.035) gates "
            "while trimming sparse TCP Flag weights (-0.045/-0.041), demonstrating data-driven weight adaptation."
        ),
        "fig3_cap": (
            "Fig. 3. Model Studio study (Default vs. Tuned): (a) validation accuracy curves; (b) per-class F1 gains "
            "(SQLi +3.76 pp, BruteForce +2.24 pp); (c) initial vs. learned feature-group weights."
        ),
        "s6c_h": "C. Cross-Dataset Generalization & Unsupervised Anomaly Detection",
        "s6c_p1": (
            "Table III and Fig. 4 show how all 8 models behave on new environments. When columns match closely "
            "(CIC-DDoS2019, 35/35), tree models transfer directly at 99.62% W-F1. On cloud-captured CSE-CIC-IDS2018 and "
            "partial-schema UNSW-NB15 (only 13/35 columns present), direct transfer drops—and StudioFlowNet-Tuned "
            "exhibits a classic specialization-vs-generalization trade-off due to its strong CIC-IDS2017 tuning. After "
            "just ~5 seconds of local retraining on the target dataset, however, StudioFlowNet-Tuned reaches 99.89% W-F1 "
            "on CIC-DDoS2019, 99.87% W-F1 (0.9996 AUC) on CSE-CIC-IDS2018, and 78.96% accuracy (+1.73 pp over Default) "
            "on UNSW-NB15, ranking #1 among all neural models."
        ),
        "s6c_p2": (
            "Fig. 5(a) shows StudioFlowNet-Tuned's confusion matrix across all six classes, while Fig. 5(b) evaluates "
            "our normal-only unsupervised detector. Without seeing a single labeled attack during training, Autoencoder + "
            "Isolation Forest achieves 1.0000 AE / 0.9888 Hybrid ROC-AUC (100% detection) on novel unseen attack patterns "
            "and 0.9973 Hybrid ROC-AUC on cloud CSE-CIC-IDS2018."
        ),
        "t3_num": "TABLE III",
        "t3_sub": "Four-Dataset Direct Transfer, Local Retraining & Normal-Only Anomaly Detection (ROC-AUC)",
        "t3_hdr": ["Real Kaggle Dataset", "Mapped", "Best Direct Transfer", "Best Local Retrain", "Studio (Def / Tun)", "Anomaly ROC-AUC"],
        "t3_rows": [
            ["CIC-IDS2017 (15.5k)", "31 / 35", "98.29% / 99.33% (LGBM)", "99.51% (XGBoost)", "96.00% / 96.51%", "0.852 AE / 0.828 Hyb"],
            ["CIC-DDoS2019", "35 / 35", "99.44% / 99.62% (RF/XGB/LGBM)", "99.95% (LGBM/MLP)", "99.89% / 99.89%", "0.846 AE / 0.795 Hyb"],
            ["CSE-CIC-IDS2018 (Cloud)", "33 / 35", "83.98% (LR) / 66.57% (LGBM)", "99.92% (RF/XGB/LGBM)", "99.89% / 99.87% (0.9996)", "0.995 AE / 0.997 Hyb"],
            ["UNSW-NB15", "13 / 35", "61.36% (LR) / 58.79% (LGBM)", "79.72% (RF) / 79.68% (XGB)", "75.73% / 76.91% (78.96% Acc)", "0.808 AE / 0.764 Hyb"],
        ],
        "fig4_cap": (
            "Fig. 4. Cross-dataset evaluation across 8 models: (a) direct transfer without retraining; (b) after local "
            "retraining on each target dataset (StudioFlowNet-Tuned leads all neural models on UNSW-NB15)."
        ),
        "fig5_cap": (
            "Fig. 5. (a) StudioFlowNet-Tuned confusion matrix on 15,036 real CIC-IDS2017 flows; (b) Unsupervised "
            "Autoencoder + Isolation Forest ROC-AUC (trained strictly on normal flows) across five evaluation scenarios."
        ),
        "s6d_h": "D. Explainable AI Fidelity and LLM Runtime Benchmarks",
        "s6d_p1": (
            "Table IV reports runtime and quality metrics for the explanation and LLM layers. On CIC-IDS2017, Integrated "
            "Gradients maintains a low completeness error of Delta = 0.00612, 33.1/64 active attention channels, and a "
            "100.0% What-If flip rate in 119.7 ms/flow. Local TF-IDF retrieval runs in 2.6–3.2 ms, while local Ollama "
            "(qwen2.5:3b) succeeded across 4/4 datasets in 1.49–4.04 s without sending any traffic data to external servers."
        ),
        "t4_num": "TABLE IV",
        "t4_sub": "Explainable AI Verification and Multi-Provider RAG-LLM Runtime Measurements",
        "t4_hdr": ["Component / Provider", "Scope", "Key Metric", "Runtime", "Primary Benefit"],
        "t4_rows": [
            ["Integrated Gradients (m=64)", "CIC-IDS2017 (DeepFlowGuardNet)", "Completeness Error Δ = 0.00612", "119.7 ms / flow (full XAI)", "Mathematically verified impact"],
            ["Attention + What-If Edit", "CIC-IDS2017 (Counterfactual)", "33.1/64 ch. | 100% flip (L1=0.21)", "Included in 119.7 ms", "Clear 'what must change?' view"],
            ["Local TF-IDF Retrieval", "4 Datasets (12 reference guides)", "Cosine Similarity: 0.181–0.215", "2.6 – 3.2 ms / query", "Instant offline fallback"],
            ["Local Ollama LLM", "Local qwen2.5:3b (4/4 OK)", "RAG-grounded plain-language summary", "1.49 – 4.04 s", "Zero external data transfer"],
            ["Cloud Google Gemini", "Gemini 3.x / 2.5 Flash-Lite", "Auto discovery + low-latency mode", "Opt-in cloud API", "High-capacity cloud generation"],
        ],
        "s7_h": "VII. LIMITATIONS & FUTURE WORK",
        "s7_p1": (
            "Our four-dataset evaluation highlights practical next steps: (1) moving models to new network environments "
            "or incomplete schemas requires brief local retraining or normal-only anomaly calibration; (2) future work "
            "should evaluate robustness against deliberate packet padding or timing obfuscation via adversarial training; "
            "and (3) extending the platform from uploaded CSV/PCAP captures to live real-time network interface monitoring "
            "will enable continuous decision support."
        ),
        "s8_h": "VIII. CONCLUSION",
        "s8_p1": (
            "This paper presented FlowGuard AI, an open-source Artificial Intelligence platform for analyzing encrypted "
            "network traffic without reading packet contents. Evaluated across four real Kaggle datasets (3.97M raw rows) "
            "with 8 models, XGBoost achieved 99.41% weighted F1 on CIC-IDS2017, while our tuned Model Studio network "
            "StudioFlowNet-Tuned (98.09% accuracy, +3.76 pp SQLi F1 over Default) ranked first among all neural models. "
            "Combined with normal-only unsupervised anomaly detection (0.9973 cloud ROC-AUC), mathematically verified "
            "explanations (Delta = 0.00612), and local Ollama (qwen2.5:3b) decision support, FlowGuard makes encrypted "
            "traffic analysis accurate, transparent, and privacy-preserving."
        ),
        "ref_h": "REFERENCES",
    }


def create_ieee_paper(output_path, lang="en"):
    c = get_content(lang)
    fig_dir = os.path.join(FIG_ROOT, lang)
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(9.0)
    normal.font.color.rgb = RGBColor(20, 20, 20)

    sec0 = doc.sections[0]
    configure_margins(sec0)
    set_section_columns(sec0, num_cols=1)
    add_page_number_footer(sec0, c["footer"])

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run(c["title"])
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(14.5)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(5)
    p_auth.paragraph_format.line_spacing = 1.03
    r_a1 = p_auth.add_run(c["author_l1"])
    r_a1.font.name = "Times New Roman"
    r_a1.font.size = Pt(10.0)
    r_a1.font.bold = True
    r_a1.font.color.rgb = RGBColor(15, 23, 42)
    r_a2 = p_auth.add_run(c["author_l2"])
    r_a2.font.name = "Times New Roman"
    r_a2.font.size = Pt(8.4)
    r_a2.font.italic = True
    r_a2.font.color.rgb = RGBColor(71, 85, 105)

    sec_body = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(sec_body)
    set_section_columns(sec_body, num_cols=2, space_twips=300)

    def add_heading(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5.5)
        p.paragraph_format.space_after = Pt(2.2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.2)
        r.font.bold = True
        r.font.color.rgb = RGBColor(15, 23, 42)
        return p

    def add_sub_heading(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(8.9)
        r.font.italic = True
        r.font.bold = True
        r.font.color.rgb = RGBColor(30, 41, 59)
        return p

    def add_body(text, indent=True, space_after=2.2):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.02
        p.paragraph_format.space_after = Pt(space_after)
        if indent:
            p.paragraph_format.first_line_indent = Inches(0.14)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(8.65)
        return p

    def add_equation(eq_text, eq_num):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1.8)
        p.paragraph_format.space_after = Pt(2.0)
        r1 = p.add_run(eq_text + "    ")
        r1.font.name = "Cambria Math"
        r1.font.size = Pt(8.4)
        r1.font.italic = True
        r2 = p.add_run(f"({eq_num})")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(8.4)

    def add_full_width_figure(img_filename, caption_text, width_in=5.95):
        s_span = doc.add_section(WD_SECTION.CONTINUOUS)
        configure_margins(s_span)
        set_section_columns(s_span, num_cols=1)

        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(2.5)
        p_img.paragraph_format.space_after = Pt(1.0)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(os.path.join(fig_dir, img_filename), width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(3.0)
        rc = p_cap.add_run(caption_text)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(7.7)
        rc.font.color.rgb = RGBColor(30, 41, 59)

        s_res = doc.add_section(WD_SECTION.CONTINUOUS)
        configure_margins(s_res)
        set_section_columns(s_res, num_cols=2, space_twips=300)

    def add_full_width_table(title_top, subtitle, headers, rows, highlight_rows=None, col_widths=None):
        s_span = doc.add_section(WD_SECTION.CONTINUOUS)
        configure_margins(s_span)
        set_section_columns(s_span, num_cols=1)

        p_t = doc.add_paragraph()
        p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_t.paragraph_format.space_before = Pt(2.5)
        p_t.paragraph_format.space_after = Pt(1.5)
        p_t.paragraph_format.keep_with_next = True
        rt1 = p_t.add_run(title_top + "\n")
        rt1.font.name = "Times New Roman"
        rt1.font.size = Pt(8.0)
        rt1.font.bold = True
        rt2 = p_t.add_run(subtitle.upper())
        rt2.font.name = "Times New Roman"
        rt2.font.size = Pt(7.6)

        tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_ieee_table_borders(tbl)

        for row_idx, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if row_idx == 0:
                trPr.append(OxmlElement("w:tblHeader"))

        for c_i, h in enumerate(headers):
            cell = tbl.cell(0, c_i)
            set_cell_background(cell, "0F172A")
            set_cell_margins(cell, top=32, bottom=32, left=45, right=45)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(h)
            r.font.name = "Times New Roman"
            r.font.size = Pt(7.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)
            if col_widths:
                cell.width = Inches(col_widths[c_i])

        hi_set = set(highlight_rows or [])
        for r_i, rdata in enumerate(rows):
            is_hi = r_i in hi_set
            bg = "FDF2F8" if (is_hi and r_i == 3) else ("EFF6FF" if is_hi else ("F8FAFC" if r_i % 2 == 0 else "FFFFFF"))
            for c_i, val in enumerate(rdata):
                cell = tbl.cell(r_i + 1, c_i)
                set_cell_background(cell, bg)
                set_cell_margins(cell, top=16, bottom=16, left=45, right=45)
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                if r_i < len(rows) - 1:
                    p.paragraph_format.keep_with_next = True
                r = p.add_run(val)
                r.font.name = "Times New Roman"
                r.font.size = Pt(7.4)
                if is_hi:
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(190, 24, 93) if r_i == 3 else RGBColor(29, 78, 216)
                if col_widths:
                    cell.width = Inches(col_widths[c_i])

        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_after = Pt(2.0)

        s_res = doc.add_section(WD_SECTION.CONTINUOUS)
        configure_margins(s_res)
        set_section_columns(s_res, num_cols=2, space_twips=300)

    # Abstract & Keywords
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.line_spacing = 1.02
    p_abs.paragraph_format.space_after = Pt(2.2)
    ra1 = p_abs.add_run(c["abs_lbl"])
    ra1.font.name = "Times New Roman"
    ra1.font.size = Pt(8.3)
    ra1.font.bold = True
    ra1.font.italic = True
    ra2 = p_abs.add_run(c["abs_txt"])
    ra2.font.name = "Times New Roman"
    ra2.font.size = Pt(8.3)
    ra2.font.bold = True

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_after = Pt(4)
    rk1 = p_kw.add_run(c["kw_lbl"])
    rk1.font.name = "Times New Roman"
    rk1.font.size = Pt(8.1)
    rk1.font.bold = True
    rk1.font.italic = True
    rk2 = p_kw.add_run(c["kw_txt"])
    rk2.font.name = "Times New Roman"
    rk2.font.size = Pt(8.1)
    rk2.font.italic = True

    add_heading(c["s1_h"])
    add_body(c["s1_p1"])
    add_body(c["s1_p2"])
    add_body(c["s1_p3"])

    add_heading(c["s2_h"])
    add_body(c["s2_p1"])
    add_body(c["s2_p2"])

    add_full_width_figure("fig1_system_architecture.png", c["fig1_cap"], width_in=6.10)

    add_heading(c["s3_h"])
    add_body(c["s3_p1"])

    add_heading(c["s4_h"])
    add_sub_heading(c["s4a_h"])
    add_body(c["s4a_p1"])
    add_equation("w = σ(W₂ · ReLU(W₁ · h_c)),    h_att = h_c ⊙ w", "1")
    add_body(c["s4a_p2"], indent=False)

    add_sub_heading(c["s4b_h"])
    add_body(c["s4b_p1"])
    add_equation("S_hybrid(x) = 0.60 · S_AE(x) + 0.40 · S_IF(x)", "2")

    add_sub_heading(c["s4c_h"])
    add_body(c["s4c_p1"])
    add_equation("IG_i(x) = (x_i − x'_i) · (1/m) · Σ_{k=1..m} 0.5·(g_k + g_{k−1})", "3")
    add_body(c["s4c_p2"], indent=False)

    add_heading(c["s5_h"])
    add_body(c["s5_p1"])
    add_full_width_table(c["t1_num"], c["t1_sub"], c["t1_hdr"], c["t1_rows"],
                         col_widths=[2.15, 0.78, 1.12, 0.75, 2.54])

    add_heading(c["s6_h"])
    add_sub_heading(c["s6a_h"])
    add_body(c["s6a_p1"])
    add_full_width_table(c["t2_num"], c["t2_sub"], c["t2_hdr"], c["t2_rows"],
                         highlight_rows=[3, 4, 6],
                         col_widths=[2.45, 0.72, 0.85, 0.78, 0.78, 0.80, 0.96])
    add_full_width_figure("fig2_cicids2017_benchmark.png", c["fig2_cap"], width_in=5.90)

    add_sub_heading(c["s6b_h"])
    add_body(c["s6b_p1"])
    add_full_width_figure("fig6_studio_default_vs_tuned.png", c["fig3_cap"], width_in=6.25)

    add_sub_heading(c["s6c_h"])
    add_body(c["s6c_p1"])
    add_body(c["s6c_p2"])
    add_full_width_table(c["t3_num"], c["t3_sub"], c["t3_hdr"], c["t3_rows"],
                         col_widths=[1.48, 0.55, 1.54, 1.25, 1.32, 1.20])
    add_full_width_figure("fig3_cross_dataset_comparison.png", c["fig4_cap"], width_in=5.95)
    add_full_width_figure("fig4_confusion_and_zeroday.png", c["fig5_cap"], width_in=5.85)

    add_sub_heading(c["s6d_h"])
    add_body(c["s6d_p1"])
    add_full_width_table(c["t4_num"], c["t4_sub"], c["t4_hdr"], c["t4_rows"],
                         col_widths=[1.45, 1.50, 1.78, 1.25, 1.36])

    add_heading(c["s7_h"])
    add_body(c["s7_p1"])
    add_heading(c["s8_h"])
    add_body(c["s8_p1"])

    add_heading(c["ref_h"])
    refs = [
        '[1] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward generating a new intrusion detection dataset and intrusion traffic characterization," in Proc. ICISSP, 2018, pp. 108–116.',
        '[2] M. Lotfollahi, M. J. Siavoshani, R. S. Zadeh, and H. R. Saberi, "Deep packet: A novel approach for encrypted traffic classification using deep learning," Soft Computing, vol. 24, no. 3, pp. 1999–2012, 2020.',
        '[3] N. Moustafa and J. Slay, "UNSW-NB15: A comprehensive data set for network intrusion detection systems," in Proc. MilCIS, 2015, pp. 1–6.',
        '[4] B. Anderson and D. McGrew, "Machine learning for encrypted malware traffic classification," in Proc. ACM SIGKDD, 2017, pp. 1723–1732.',
        '[5] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. ACM SIGKDD, 2016, pp. 785–794.',
        '[6] G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in Proc. NeurIPS, 2017, pp. 3146–3154.',
        '[7] L. Breiman, "Random forests," Machine Learning, vol. 45, no. 1, pp. 5–32, 2001.',
        '[8] J. Hu, L. Shen, and G. Sun, "Squeeze-and-excitation networks," in Proc. IEEE/CVF CVPR, 2018, pp. 7132–7141.',
        '[9] K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in Proc. IEEE/CVF CVPR, 2016, pp. 770–778.',
        '[10] F. T. Liu, K. M. Ting, and Z.-H. Zhou, "Isolation forest," in Proc. IEEE ICDM, 2008, pp. 413–422.',
        '[11] M. Sundararajan, A. Taly, and Q. Yan, "Axiomatic attribution for deep networks," in Proc. ICML, 2017, pp. 3319–3328.',
        '[12] S. M. Lundberg et al., "From local explanations to global understanding with explainable AI for trees," Nature Machine Intelligence, vol. 2, no. 1, pp. 56–67, 2020.',
        '[13] S. Wachter, B. Mittelstadt, and C. Russell, "Counterfactual explanations without opening the black box," Harvard J. Law & Tech., vol. 31, no. 2, pp. 841–887, 2018.',
        '[14] G. Apruzzese, P. Laskov, and A. Tastevin, "SoK: The dual role of large language models in cybersecurity," IEEE Trans. Dependable Secure Comput., 2024.',
        '[15] P. Lewis et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," in Proc. NeurIPS, 2020, pp. 9459–9474.',
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 0.98
        p.paragraph_format.space_after = Pt(0.8)
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(7.1)

    s_end = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_margins(s_end)
    set_section_columns(s_end, num_cols=1)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"IEEE Paper ({lang.upper()}) created at: {output_path}")


if __name__ == "__main__":
    create_ieee_paper(os.path.join(BASE_DIR, "docs", "Encrypted_Traffic_DDoS_WebAttack_Detection_Paper.docx"), lang="en")
    create_ieee_paper(os.path.join(BASE_DIR, "docs", "Sifreli_Ag_Trafigi_DDoS_WebSaldiri_Tespiti_Makale_TR.docx"), lang="tr")
