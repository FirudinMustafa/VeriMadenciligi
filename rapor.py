"""Kayıtlı sonuçlardan Word şablonu üzerinde raporu oluşturur ve Word ile PDF'e aktarır."""
from pathlib import Path
import json, sys
import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

# Kapak bilgileri
YOUTUBE = 'https://www.youtube.com/watch?v=8iXeUHIAUcM'
TARIH = '28.12.2026'

out = Path('sonuclar')
prefix = 'UgurKaynar_23040301136_superikili_FET445_'
sablon = 'Veri_Madenciligi_Final_Projesi_Sablonu__1_.docx'
uye = {'Ortak': 'Ortak referans', 'Ugur': 'Uğur Kaynar', 'Firudin': 'Firudin Mustafayev'}
secim = {'Ortak': 'Tümü (96)', 'Ugur': 'ANOVA F (40)', 'Firudin': 'ET önemi (50)'}


def s(v, n=4):
    return f'{v:.{n}f}'.replace('.', ',').replace('-', '−')


def b(v):
    return f'{int(v):,}'.replace(',', '.')


def yaz():
    doc = Document(sablon)
    doc.core_properties.title = 'Hangi yolcular uçuş deneyimlerinden memnun kalır?'
    doc.core_properties.author = doc.core_properties.last_modified_by = 'Uğur Kaynar, Firudin Mustafayev'
    body = doc._element.body
    for e in list(body):
        if not e.tag.endswith('sectPr'):
            body.remove(e)
    sec = doc.sections[0]
    sec.header.paragraphs[0].text = 'Veri Madenciliği (FET445)  ·  Final Projesi Raporu  ·  Super ikili'
    sec.left_margin = sec.right_margin = Cm(2.1)
    sec.top_margin = sec.bottom_margin = Cm(2)
    normal = doc.styles['Normal']
    normal.font.size = Pt(10.5)
    normal.font.name = 'Calibri'
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for style in doc.styles:
        if style.name in ['Heading 1', 'Heading 2']:
            style.element.xpath('./w:name')[0].set(qn('w:val'), style.name.lower())

    def p(t):
        return doc.add_paragraph(t)

    def h1(t, yeni=False):
        a = doc.add_heading(t, 1)
        a.paragraph_format.page_break_before = yeni
        a.paragraph_format.keep_with_next = True

    def h(t):
        doc.add_heading(t, 2).paragraph_format.keep_with_next = True

    def tab(cols, rows, size=9, genislik=None, kalin=()):
        t = doc.add_table(rows=0, cols=len(cols))
        for i, row in enumerate([cols] + list(rows)):
            r = t.add_row()
            pr = r._tr.get_or_add_trPr()
            pr.append(OxmlElement('w:cantSplit'))
            if not i:
                pr.append(OxmlElement('w:tblHeader'))
            for j, (c, v) in enumerate(zip(r.cells, row)):
                sh = OxmlElement('w:shd')
                sh.set(qn('w:val'), 'clear')
                sh.set(qn('w:fill'), '184562' if not i else ('EAF3F5' if i % 2 else 'F5F8FA'))
                c._tc.get_or_add_tcPr().append(sh)
                if genislik:
                    c.width = Cm(genislik[j])
                a = c.paragraphs[0]
                a.paragraph_format.space_before = a.paragraph_format.space_after = Pt(2)
                a.paragraph_format.line_spacing = 1
                k = a.add_run(str(v))
                k.font.size = Pt(size)
                if not i:
                    k.bold = True
                    k.font.color.rgb = RGBColor.from_string('FFFFFF')
                elif (i - 1, j) in kalin:
                    k.bold = True
                if str(v).startswith('[') and str(v).endswith(']') and len(str(v)) > 4:
                    k.font.highlight_color = WD_COLOR_INDEX.YELLOW
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def altyazi(t):
        a = p('')
        k = a.add_run(t)
        k.font.size = Pt(9.5)

    def fig(n, t, w=15.0):
        doc.add_picture(str(out / (n + '.png')), width=Cm(w))
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        altyazi(t)

    def csv(n, **k):
        return pd.read_csv(out / (n + '.csv'), **k)

    e = json.loads((out / 'eda.json').read_text())
    t = csv('ekip')
    r = t[t.kazanan == True].iloc[0]
    base = t[t.model == 'Kukla'].iloc[0]
    g = csv('gruplar').set_index('Grup')
    cm = csv('matris', header=None)
    onem = csv('onem')
    ms = ['F1', 'ACC', 'P', 'R']

    def al(yol, model):
        return t[(t.yol == yol) & (t.model == model)].iloc[0]

    # Kapak
    doc.add_heading('Hangi yolcular uçuş deneyimlerinden memnun kalır?', 0)
    p('İstanbul Topkapı Üniversitesi  ·  Veri Madenciliği (FET445)  ·  Final Projesi Raporu')
    tab(['Alan', 'Bilgi'], [
        ['Ders / dönem', 'Veri Madenciliği (FET445), Güz 2026'],
        ['Rota', 'Sınıflandırma (ikili)'],
        ['Ekip adı', 'superikili'],
        ['GitHub deposu', 'https://github.com/FirudinMustafa/VeriMadenciligi'],
        ['YouTube sunumu', YOUTUBE],
        ['Veri seti', 'Airline Passenger Satisfaction [1], https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction. Lisans: Other (specified in description)'],
        ['Teslim tarihi', TARIH]], 10, [4, 12.8])
    tab(['Ad Soyad', 'Öğrenci numarası', 'E-posta', 'Temel sorumluluklar'], [
        ['Uğur Kaynar', '23040301136', 'ugurkaynar@stu.topkapi.edu.tr', 'Veri hazırlığı, EDA, ANOVA yolu ve modelleri, dokümantasyon'],
        ['Firudin Mustafayev', '22040301139', 'firudinmustafayev@stu.topkapi.edu.tr', 'Ağaç tabanlı seçim yolu ve modelleri, hata ve önem analizi']], 9, [3.3, 2.8, 5.4, 5.3])
    h('Özet')
    p(f'Uçuş sonrası anketten bir yolcunun genel memnuniyet yanıtını sınıflandırdık. 129.880 kayıtta kukla, iki temel ve iki topluluk modelini aynı beş katta, tüm göstergelerle ve iki ayrı öznitelik seçimiyle karşılaştırdık. En iyi sonuç 96 göstergeyi kullanan Extra Trees modelinden geldi: testte makro F1 {s(r.TF1)}, memnun sınıfı duyarlılığı {s(r.TR)}. Öznitelik seçimi skoru artırmadı ama aşırı öğrenme farkını azalttı. Eco kabinde duyarlılık {s(g.R["Eco"], 3)} düzeyinde kaldı.')

    h1('1. Problem Tanımı ve Motivasyon', True)
    h('1.1 Araştırma sorusu')
    p('Yolcunun yaşı, seyahat biçimi, uçuş bilgileri, gecikmeleri ve hizmet değerlendirmeleriyle genel memnuniyet yanıtını ne kadar doğru sınıflandırabiliriz? Bu çalışma, havayolunun müşteri memnuniyetiyle ilgilenen ekibine hangi hizmetlere ve yolcu gruplarına daha çok dikkat etmesi gerektiği konusunda yardımcı olabilir. Hizmet puanları uçuştan sonra verildiği için uçuş öncesi tahmin yapmıyoruz.')
    h('1.2 Rota ve görev türü')
    p('Her kayıt iki olası yanıttan birini taşıdığı için ikili sınıflandırmayı seçtik.')
    h('1.3 Hedef değişken')
    p('Hedef satisfaction sütunudur. Pozitif sınıf 1 “satisfied”, diğer sınıf 0 “neutral or dissatisfied” olarak kodlandı. İkinci sınıf nötr yanıtları da içerdiğinden bu yolcuların tamamını memnuniyetsiz saymak doğru olmaz.')
    h('1.4 Başarı ölçütleri')
    p('Proje önerisinde, modellemeden önce iki eşik belirledik: makro F1 ≥ 0,85 ve memnun sınıfı duyarlılığı ≥ 0,85. Modelin, hep en kalabalık sınıfı söyleyen kukla modeli de geçmesi gerekiyor.')

    h1('2. Proje Yönetimi')
    h('2.1 Zaman çizelgesi')
    tab(['Hafta', 'Görev', 'Sorumlu', 'Tarihler (plan)'], [
        ['9–10', 'Soru, veri seti ve proje önerisi (26.11.2026)', 'Ortak', '16–29.11.2026'],
        ['10–11', 'Veri sözlüğü, dağılımlar, temizleme', 'Uğur', '23.11–06.12.2026'],
        ['11–12', 'İki seçim yolu, modeller ve hiperparametre ayarı', 'Her üye kendi yolu', '30.11–13.12.2026'],
        ['13', 'Karşılaştırma, hata ve önem analizi', 'Firudin ve Uğur', '14–20.12.2026'],
        ['14–Finaller', 'Rapor, README, sunum, GitHub ve ALMS teslimi', 'Ortak', '21.12.2026 ve sonrası']], 9, [2.2, 7.8, 3.2, 3.6])
    p('Plandan sapma: Öneride algoritmaları üyeler arasında paylaşmıştık. Modelleme aşaması ölçütleri her üyeden kukla, en az iki temel ve en az iki topluluk modeli istediği için paylaşımı öznitelik seçim yoluna göre yeniden yaptık.')
    h('2.2 Roller ve katkı beyanı')
    tab(['Ekip üyesi', 'Katkı'], [
        ['Uğur Kaynar', 'Veri hazırlığı ve keşifsel analiz; ANOVA F ile öznitelik seçimi; bu yolda beş modelin eğitimi; lojistik katsayı analizi; rapor §1, §4–6 ve README; defter 1.'],
        ['Firudin Mustafayev', 'Ağaç tabanlı öznitelik seçimi; bu yolda beş modelin eğitimi; hata, alt grup ve permütasyon önemi analizi; rapor §7–10; defter 2.'],
        ['Ortak', 'Araştırma sorusu ve veri seti seçimi; rapor §2, §3, §11 ve §12; sunum videosu; GitHub ve ALMS teslimi.']], 9, [3.8, 13])
    h('2.3 Teslimler')
    p('Rapor (PDF), proje önerisi, iki numaralı notebook, Python dosyaları, README, veri sözlüğü, veri indirme betiği, sonuç dosyaları ve sunum (.mp4). Aynı dosyalar GitHub deposunda ve ALMS’ye yüklenen tek ZIP içinde yer alır.')

    h1('3. İlgili Çalışmalar')
    h('3.1 Temel kaynaklar')
    p('Doğan ve Bozkurt [2], 129.880 gözlemde rastgele ormanı lojistik regresyonla beş katlı çapraz doğrulama altında karşılaştırdı; rastgele orman doğrusal modeli geçti ve ROC-AUC 0,9936 oldu. Biz de bu yüzden ağaç tabanlı modelleri denemek istedik.')
    p('Mittal ve arkadaşları [3] aynı büyüklükteki yolcu verisinde birden çok algoritmayı karşılaştırdı ve en yüksek doğruluğu rastgele ormanda buldu.')
    h('3.2 Karşılaştırma')
    tab(['Çalışma', 'Veri', 'Yöntem', 'Metrik', 'Raporlanan sonuç'], [
        ['Doğan ve Bozkurt, 2026 [2]', '129.880', 'Rastgele orman', 'Doğruluk / F1', '0,9585 / 0,9618'],
        ['Mittal ve ark., 2026 [3]', '129.880', 'Rastgele orman', 'Doğruluk / F1', '0,9583 / 0,9515'],
        ['Bu çalışma (test)', '129.880', 'Extra Trees', 'Doğruluk / makro F1', f'{s(r.TACC)} / {s(r.TF1)}']], 9)
    p('Test bölmeleri ve F1 ortalama biçimleri farklı olabileceğinden bu sayılar sadece fikir vermesi için yazıldı. Bizim modelimiz daha iyi demek doğru olmaz.')
    h('3.3 Boşluk ve katkı')
    p('Aynı algoritmaları önce bütün göstergelerle, sonra iki farklı seçim tekniğiyle ve aynı katlarda değerlendiriyoruz. Böylece hem algoritmanın hem de öznitelik seçiminin etkisini ayrı ayrı görebiliyoruz. Ayrıca modelin farklı yolcu gruplarında nasıl çalıştığına da baktık.')

    h1('4. Veri Tanımı')
    h('4.1 Veri seti ve kaynağı')
    p('Veri seti Kaggle’da TJ Klein tarafından yayımlandı; John D’nin paylaştığı bir havayolu anketinin sınıflandırma için temizlenmiş sürümüdür [1]. Anketin tarihi, havayolu ve örnekleme biçimi veri kartında belirtilmiyor. Lisans alanı “Other (specified in description)” olmakla birlikte açıklamada ayrı bir lisans metni yok. Bu nedenle ham veriyi yeniden dağıtmıyor, yalnızca kaynağını ve indirme adımını veriyoruz.')
    h('4.2 Boyut ve şema')
    p('Bir satır, bir yolcunun bir uçuşla ilgili anket yanıtıdır. Toplam 129.880 satır ve 25 sütun vardır: 22 girdi (4 sayısal, 4 nominal, 14 sıralı hizmet puanı), 2 kayıt tanımlayıcısı ve 1 hedef. Memnun sınıfı 56.428 (%43,45), diğer sınıf 73.452 (%56,55) kayıttır. Veri yönergedeki boyut gerekliliğini karşılar.')
    tab(['Öznitelik grubu', 'Tür', 'Birim / aralık', 'Açıklama'], [
        ['Age, Flight Distance', 'sayısal', f'{e["age"][0]}–{e["age"][1]} yıl; 31–4.983 (birim verilmemiş)', 'Yaş ve uçuş mesafesi'],
        ['Departure / Arrival Delay', 'sayısal', 'dakika', 'Kalkış ve varış gecikmesi'],
        ['Gender, Customer Type, Type of Travel, Class', 'nominal', '2–3 düzey', 'Yolcu ve seyahat bilgisi'],
        ['14 hizmet puanı', 'sıralı', '1–5; 0 ayrı düzey', 'Wi-Fi, biniş, koltuk, temizlik vb.'],
        ['satisfaction', 'ikili hedef', '0 / 1', 'Pozitif sınıf satisfied, oranı %43,45']], 9, [5, 2.2, 5, 4.6])
    p('Her değişkenin adı, açıklaması, türü, birimi, eksik yüzdesi ve rolü Ek A’daki veri sözlüğündedir. id ve satır numarası sütunları bilgi taşımadığı için dışarıda bırakıldı. Hedefi doğrudan kopyalayan veya ondan türetilmiş bir sütun bulmadık; Wi-Fi puanındaki çok güçlü ilişkiyi §5.3’te ayrıca anlattık.')
    h('4.3 Veriye erişim')
    p('indir.py betiği CSV dosyalarını Kaggle’dan data klasörüne alır. Kaggle giriş isterse README’deki elle indirme adımı izlenir.')
    h('4.4 Etik, gizlilik ve yanlılık')
    p('Veride ad veya iletişim bilgisi yok. Cinsiyet ve yaş hassas öznitelik sayılabileceği için performansı bu gruplarda ayrıca ölçtük (§9.2). Anketi doldurmayan yolcular veride yok, bu yüzden sonuçlar bütün yolcular için geçerli olmayabilir. Modeli tek tek yolcular hakkında karar vermek için değil, hizmetlere genel olarak bakmak için düşündük.')

    h1('5. Keşifsel Veri Analizi (EDA)')
    p('Bu bölümdeki bütün hesaplar ve veriyi değiştiren kararlar yalnızca 103.904 satırlık eğitim kümesine dayanır.')
    h('5.1 Veri kalitesi')
    p(f'Yalnızca varış gecikmesinde eksik değer var: {b(e["missing"])} satır (%0,30). Tekrarlanan kayıt yok. Kalkış gecikmesinin %{s(100 * e["uc"], 1)} kadarı çeyrekler arası aralık ölçütüne göre aykırı ({s(e["sinir"], 0)} dakikanın üzeri). Bunlar gerçek gecikmeler olabileceği için silinmedi. {b(e["zero"])} satırda en az bir hizmet puanı 0’dır; Wi-Fi için bu değer “uygulanamaz” demektir [1].')
    h('5.2 Dağılımlar ve sınıf dengesi')
    fig('anket', f'Şekil 1. Sınıf dağılımı ve biniş puanına göre memnuniyet. Memnuniyet 1 puanda %{s(100 * e["low"], 1)}, 2 puanda %11,5, 5 puanda %{s(100 * e["high"], 1)}. Artış düzenli olmadığı için puanları ayrı düzeyler olarak kodladık.')
    fig('yas', f'Şekil 2. Yaş ve kalkış gecikmesi dağılımı. Gecikmenin medyanı 0, ortalaması 14,8, en büyüğü {b(e["maxdelay"])} dakika. Dağılım sağa çarpık olduğu için eksik değerleri ortalamayla değil medyanla doldurduk.')
    h('5.3 Hedefle ilişkiler')
    fig('hedef', 'Şekil 3. Özniteliklerin memnuniyetle ilişkisi. Biniş puanı en güçlü tek değişkenli ilişkiyi, gecikmeler ise zayıf ilişki gösteriyor. İş seyahatlerinde ve Business kabinde memnuniyet daha yüksek olduğundan kategorik alanları modelde tuttuk.', 16)
    p('Wi-Fi puanında dikkatimizi çeken bir durum var: 0 veya 5 veren 14.572 yolcunun %99,2’si memnun; kişisel seyahatte 1–3 veren 25.182 yolcunun ise hiçbiri memnun değil. Eğitim verisinin yaklaşık %38’i bu iki duruma uyuyor. Wi-Fi puanı hedeften türetilmiş bir sütun değil, ayrı bir anket sorusudur; bu yüzden modelde tuttuk. Nedenini bilmiyoruz; anketten veya verinin temizlenmesinden kaynaklanıyor olabilir. Skorlarımızın yüksek çıkmasında bunun da payı var (§10.2).')
    h('5.4 Korelasyonlar ve tekrar eden bilgi')
    eng = dict(zip(csv('sozluk')['Sütun'], csv('sozluk')['Anlam']))
    cift = '; '.join(f'{eng[x]} – {eng[y]} ({s(v, 2)})' for x, y, v in e['cift'])
    fig('korelasyon', f'Şekil 4. Spearman korelasyonları. En yüksek üç çift: {cift}. Bilginin bir kısmı tekrar ettiği için daha küçük öznitelik kümelerini denemeye karar verdik.', 11.5)

    h1('6. Veri Hazırlığı')
    p('Ekip tek bir ortak hazırlık prosedürü kullanır (deney.py, hazirla işlevi). Veriden öğrenilen her adım scikit-learn Pipeline [4] içinde, yalnızca ilgili eğitim katından öğrenilir.')
    h('6.1 Temizleme')
    p('Sütun adları, kayıt sayısı ve hedef etiketleri otomatik denetlenir. Tekrarlanan kayıt bulunmadığından satır silinmedi; iki tanımlayıcı sütun çıkarıldı.')
    h('6.2 Eksik değerler')
    p('Varış gecikmesi, eğitim katının medyanıyla doldurulur. Satırı silmek diğer 21 bilgiyi de kaybettirirdi.')
    h('6.3 Dönüşümler ve kodlama')
    p('Dört sayısal sütun standartlaştırılır. Dört nominal alan ve 14 hizmet puanı one-hot ile gösterge sütunlarına açılır; böylece 0 değeri en düşük puanla karışmaz. Bu yöntemin eksisi, puanların sırasını (1 < 2 < 3 gibi) modele doğrudan vermemesidir.')
    h('6.4 Öznitelik mühendisliği')
    p('Kodlama 22 girdiden 96 gösterge üretir. Oran veya toplam puan gibi ek öznitelikler türetmedik, çünkü sonuçları yorumlamak zorlaşacaktı.')
    h('6.5 Öznitelik seçimi ve boyut indirgeme')
    tab(['Yol', 'Teknik', 'Gösterge', 'Gerekçe', 'Zayıf yönü'], [
        ['Ortak referans', 'Seçim yok', '96', 'Karşılaştırma tabanı', 'Tekrar eden bilgi içerir'],
        ['Uğur Kaynar', 'Filtre: ANOVA F (SelectKBest)', '40', 'Hızlı, modelden bağımsız', 'Etkileşimleri görmez'],
        ['Firudin Mustafayev', 'Gömülü: Extra Trees önemi (SelectFromModel)', '50', 'Etkileşimleri yakalayabilir', 'Sayısal alanları öne çıkarabilir']], 9, [3.2, 4.6, 1.8, 3.6, 3.6])
    p('Seçim her katta yeniden yapılır. Seçilen sayılar farklı (40 ve 50) olduğu için iki yol arasındaki fark sadece seçim tekniğinden kaynaklanmıyor olabilir. Tüm eğitim verisinde seçilen göstergeler Ek B’dedir. Hizmet adlarını yorumlayabilmek için PCA kullanmadık.')

    h1('7. Yöntemler')
    h('7.1 Temel model (baseline)')
    p('DummyClassifier her yolcu için en sık sınıfı tahmin eder. Diğer modellerin geçmesi gereken alt sınırdır.')
    h('7.2 Aday modeller')
    p('Aşağıdaki beş modelin tamamını her üye kendi öznitelik kümesiyle eğitti.')
    tab(['Model', 'Tür', 'Neden seçildi?', 'Aranan ayarlar', 'Seçilen'], [
        ['Kukla', 'Alt sınır', 'Çoğunluk tahmininin düzeyi', '–', '–'],
        ['Lojistik regresyon', 'Temel', 'Yorumlanabilir doğrusal referans', 'C = 0,1 / 1', '1'],
        ['Karar ağacı', 'Temel', 'Eşikler ve etkileşimler', 'Derinlik 8 / 16', '16'],
        ['Rastgele orman (RF) [5]', 'Topluluk', 'Tek ağacın değişkenliğini azaltır', 'Derinlik 14 / sınırsız', 'sınırsız'],
        ['Extra Trees (ET)', 'Topluluk', 'Rastgele eşiklerle daha fazla çeşitlilik', 'Derinlik 14 / sınırsız', 'sınırsız']], 9, [3.8, 2, 4.8, 3.8, 2.4])
    h('7.3 Hiperparametre ayarı')
    p('GridSearchCV yalnızca eğitim verisinde, ortalama makro F1’i en yüksek ayarı seçti; üç yolda da aynı ayarlar kazandı. Topluluk modelleri 64 ağaç ve yaprak başına en az 2 örnek kullanır. Kendi bilgisayarımızda uzun sürmemesi için az sayıda ayar denedik.')
    h('7.4 Sınıf dengesizliği')
    p('Sınıf oranları yaklaşık %43 ve %57 olduğundan ağırlıklandırma veya yeniden örnekleme gerekmedi. Katmanlı katlar oranı korur, makro F1 iki sınıfa eşit ağırlık verir.')

    h1('8. Değerlendirme Tasarımı')
    h('8.1 Doğrulama protokolü')
    p('Veri setinin hazır eğitim (103.904) ve test (25.976) ayrımını kullandık; proje önerisinde de bu ayrımı belirtmiştik. Memnun oranı eğitimde %43,33, testte %43,90 olduğundan bölme sınıf oranını yaklaşık korur, ancak hangi tohumla yapıldığı yayımlanmamıştır. İki dosyada ortak kayıt numarası olmadığını kodda denetliyoruz.')
    p('Eğitim verisinde 445 tohumuyla katmanlı 5 kat oluşturduk ve indeksleri katlar.npz dosyasında sakladık. Bütün üyeler ve modeller aynı katları kullanır. Her yolun en iyi modelini çapraz doğrulama (ÇD) ile seçtik. Sonra bu üç modeli test kümesinde bir kez ölçtük ve test skoruna bakarak hiçbir şeyi değiştirmedik. Aynı katlar hem ayar seçimi hem karşılaştırma için kullanıldığından ÇD skorları biraz iyimser olabilir.')
    h('8.2 Metrikler')
    tab(['Ölçüt', 'Neden uygun?'], [
        ['Makro F1 (birincil)', 'İki sınıfta kesinlik ile duyarlılığı birlikte ve eşit ağırlıkla değerlendirir.'],
        ['Doğruluk (ACC)', 'Sınıflar dengeye yakın olduğu için genel doğru oranı anlamlıdır.'],
        ['Kesinlik (P)', 'Memnun denilen yolcuların gerçekten memnun olma oranıdır.'],
        ['Duyarlılık (R)', 'Memnun yolcuların ne kadarının yakalandığını gösterir; ikinci başarı eşiğimizdir.']], 9, [4, 12.8])
    p('Karar eşiği varsayılan 0,5’tir; eşik ayarı yapılmadı.')

    h1('9. Sonuçlar ve Yorumlama', True)
    h('9.1 Model karşılaştırması')
    satir, kalin = [], set()
    for i, (_, a) in enumerate(t.iterrows()):
        test = [s(a['T' + m], 3) if pd.notna(a['T' + m]) else '–' for m in ms]
        satir.append([uye[a.yol], secim[a.yol], {'Ağaç': 'Karar ağacı'}.get(a.model, a.model)] + [('*' if a[m] == t[m].max() else '') + f'{s(a[m], 3)} ± {s(a[m + "ss"], 3)}' for m in ms] + test)
        kalin |= {(i, 3 + j) for j, m in enumerate(ms) if a[m] == t[m].max()}
    tab(['Üye', 'Öznitelik yolu', 'Model', 'F1 (ÇD)', 'ACC (ÇD)', 'P (ÇD)', 'R (ÇD)', 'F1 test', 'ACC test', 'P test', 'R test'], satir, 7, [1.9, 1.75, 1.5, 1.85, 1.85, 1.85, 1.85, 1.05, 1.05, 1.05, 1.05], kalin)
    ug, fi, rf = al('Ugur', 'ET'), al('Firudin', 'ET'), al('Ortak', 'RF')
    altyazi('Tablo 1. Ekip karşılaştırması. ÇD: eğitim verisinde 5 katın ortalaması ± standart sapması. F1 makro ortalamadır. Yıldız her ölçütte en yüksek ÇD değerini gösterir. Test skoru yalnızca ÇD ile seçilen finalistler için vardır. Eğitim süreleri defterlerdeki tablolardadır.')
    p(f'En iyi kombinasyon 96 göstergenin tamamını kullanan Extra Trees oldu: ÇD makro F1 {s(r.F1)} ± {s(r.F1ss)}, test {s(r.TF1)}. Kukla modele göre kazanç {s(r.F1 - base.F1)} puan. Rastgele ormanla fark ({s(r.F1 - rf.F1)}) standart sapmadan küçük olduğu için iki model neredeyse aynı diyebiliriz.')
    p(f'Neden kazandı? Topluluk modelleri lojistik regresyonu yaklaşık {s(r.F1 - al("Ortak", "Lojistik").F1, 3)} puan geçti; bunun nedeni, lojistik regresyonun Wi-Fi puanı ile seyahat amacı gibi birlikte etki eden bilgileri (§5.3) tam yakalayamaması olabilir. Çok sayıda ağacın ortalaması tek karar ağacına göre {s(r.F1 - al("Ortak", "Ağaç").F1, 3)} puan ekledi. Zayıf görünen göstergeler de biraz bilgi taşıdığı için hepsini kullanmak skoru az da olsa artırdı.')
    p(f'Öznitelik seçimi: ANOVA ile 40 göstergeye inmek Extra Trees skorunu {s(ug.F1)} düzeyine ({s(ug.F1 - r.F1)}), ağaç tabanlı seçimle 50 göstergeye inmek {s(fi.F1)} düzeyine ({s(fi.F1 - r.F1)}) getirdi. Buna karşılık eğitim ile ÇD skoru arasındaki aşırı öğrenme farkı {s(r.egitim - r.F1, 3)} değerinden sırasıyla {s(ug.egitim - ug.F1, 3)} ve {s(fi.egitim - fi.F1, 3)} değerine indi.')
    h('9.2 Hata analizi')
    fig('matris', f'Şekil 5. Seçilen modelin test karışıklık matrisi. {cm.iloc[0, 1]} nötr veya olumsuz yanıt memnun sanıldı, {cm.iloc[1, 0]} memnun yolcu kaçırıldı.', 8)
    hata = csv('hatalar').sort_values('mean').iloc[-1]
    p(f'Tipik hata, memnun bir yolcunun kaçırılmasıdır; hataların üçte ikisi bu türdedir. Kabin ve seyahat amacı birlikte bakıldığında en yüksek hata oranı {hata.iloc[0]} kabinde iş seyahati yapanlardadır: %{s(100 * hata["mean"], 1)} (n = {b(hata["size"])}).')
    etiket = {'Female': 'Kadın', 'Male': 'Erkek', 'Business': 'Business kabin', 'Eco': 'Eco kabin', 'Eco Plus': 'Eco Plus kabin', '(0, 24]': '24 yaş ve altı', '(24, 44]': '25–44 yaş', '(44, 64]': '45–64 yaş', '(64, 150]': '65 yaş ve üstü'}
    tab(['Alt grup (test)', 'N', 'Memnun oranı', 'Makro F1', 'Doğruluk', 'Kesinlik', 'Duyarlılık'], [[etiket[k], b(a.N), '%' + s(100 * a.Memnun, 1)] + [s(a[m], 3) for m in ms] for k, a in g.iterrows()], 9)
    altyazi('Tablo 2. Seçilen modelin alt gruplardaki test performansı.')
    p(f'Kadın ve erkek yolcular arasındaki duyarlılık farkı küçük ({s(abs(g.R["Female"] - g.R["Male"]), 3)}). Buna karşılık duyarlılık Business kabinde {s(g.R["Business"], 3)} iken Eco kabinde {s(g.R["Eco"], 3)}, 65 yaş ve üstünde {s(g.R["(64, 150]"], 3)} oldu. 0,85 eşiği genelde aşılsa da bu iki grupta aşılmıyor. İki grupta da memnun oranı düşük olduğundan model diğer sınıfa daha kolay yöneliyor. Bu gruplarda modelin sonucuna daha dikkatli bakmak gerekir.')
    h('9.3 Yorumlama')
    fig('onem', 'Şekil 6. Permütasyon önemi: bir sütun karıştırıldığında test makro F1 değerindeki ortalama düşüş (3 tekrar).', 12.5)
    p(f'En etkili alan seyahat amacı ({s(onem.iloc[0, 1], 3)}), ardından Wi-Fi puanı ({s(onem.iloc[1, 1], 3)}) ve müşteri bağlılığı ({s(onem.iloc[2, 1], 3)}) geliyor. Yani model önce yolcunun neden uçtuğuna, sonra hizmetlere bakıyor. İlişkili hizmetler birbirinin yerini tutabildiği için düşük önem, o hizmetin yolcu için önemsiz olduğu anlamına gelmez.')

    h1('10. Tartışma, Sınırlılıklar ve Riskler')
    h('10.1 Ne işe yaradı, ne yaramadı')
    p(f'İşe yarayanlar: Topluluk modelleri iki başarı eşiğini de testte aştı (makro F1 {s(r.TF1)}, duyarlılık {s(r.TR)}). Ortak katlar, üyelerin sonuçlarını doğrudan karşılaştırmamızı sağladı.')
    et = csv('Ortak_ET_arama')
    p(f'İşe yaramayanlar: İki öznitelik seçimi de skoru artırmadı. Ağaç derinliğini 14 ile sınırlamak aşırı öğrenmeyi önlemek yerine skoru düşürdü (Extra Trees {s(et.mean_test_F1.max())} yerine {s(et.mean_test_F1.min())}). Lojistik regresyonda C değerini değiştirmek 0,001’den az fark yarattı.')
    h('10.2 Sınırlılıklar')
    p('Veri: Hizmet puanları ve genel yanıt aynı ankettedir; yolcunun genel izlenimi bütün cevaplarını etkilemiş olabilir. Bu yüzden önem değerleri neden-sonuç anlamına gelmez. Anketin hangi havayoluna ve hangi yıla ait olduğunu bilmiyoruz, sonuçlar her şirket için geçerli olmayabilir. Nötr ve olumsuz yanıtlar tek sınıftadır. §5.3’te anlattığımız Wi-Fi durumu başka bir ankette olmazsa skor düşebilir. Wi-Fi puanını çıkarıp ayrı bir deney yapmadık.')
    p('Yöntem ve değerlendirme: Her model için az sayıda ayar denedik ve tek bir test kümesi kullandık. Ayarları da aynı katlarda seçtiğimiz için ÇD skorları biraz iyimser olabilir.')
    h('10.3 Riskler ve önlemler')
    tab(['Öneride beklenen risk', 'Gerçekte ne oldu ve nasıl ele alındı?'], [
        ['Lisans ifadesi standart değil', 'Veri kartında ayrı bir lisans metni bulunamadı. Ham veri dağıtılmıyor; kaynak gösterilip indirme adımı veriliyor.'],
        ['Eksik değerler ve uç gecikmeler', 'Eksikler Pipeline içinde medyanla dolduruldu. Uç gecikmeler korundu; gecikmelerin model önemi düşük çıktı.'],
        ['Anket yanlılığı ve genellenebilirlik', 'Alt grup performansı ölçüldü; Eco kabin ve 65 yaş üstü için düşük duyarlılık raporlandı.'],
        ['Çalışma süresi', 'Az sayıda ayar ve ağaç kullandık; deneyin tamamı birkaç dakikada bitiyor.']], 9, [5.2, 11.6])

    h1('11. Yeniden Üretilebilirlik')
    h('11.1 Ortam')
    p((out / 'ortam.txt').read_text(encoding='utf8') + ' İşlemci Intel Core i5-11400H. Bütün rastgele işlemlerde tohum 445’tir. Paket sürümleri requirements.txt dosyasında sabitlenmiştir.')
    h('11.2 Depo içeriği')
    p('https://github.com/FirudinMustafa/VeriMadenciligi: rapor ve öneri (PDF), iki numaralı notebook, deney.py, indir.py, rapor.py, requirements.txt, README, sunum (.mp4) ve sonuclar klasörü (veri sözlüğü, kat indeksleri, arama sonuçları, ekip tablosu, şekiller).')
    h('11.3 Sonuçların yeniden üretilmesi')
    p('(1) Python 3.12 ile sanal ortam kurup requirements.txt paketlerini yükleyin. (2) indir.py ile veriyi alın. (3) deney.py ile bütün karşılaştırmayı ve son testi çalıştırın. (4) 1 ve 2 numaralı defterleri sırayla çalıştırın; her defter kendi modellerini yeniden eğitir ve sonucun ekip tablosuyla aynı olduğunu denetler. Bütün yollar görelidir.')

    h1('12. Sonuç')
    p(f'Yolcu, seyahat ve hizmet bilgileri genel memnuniyet yanıtını yüksek doğrulukla sınıflandırmaya yetiyor: Extra Trees 25.976 test kaydının %{s(100 * r.TACC, 2)} kadarını doğru sınıflandırdı, makro F1 {s(r.TF1)} ve duyarlılık {s(r.TR)} ile önerideki iki eşiği aştı. Seyahat amacı ve Wi-Fi puanı en belirleyici bilgilerdi. 40 gösterge bile makro F1’i yalnızca {s(r.F1 - ug.F1, 3)} puan düşürdü; daha kısa bir anket de işe yarayabilir.')
    p('Sonraki adımlar: Wi-Fi puanı olmadan skorun ne kadar değiştiğini ölçmek, hizmet puanlarını çıkarıp yalnızca uçuş öncesinde bilinen alanlarla aynı deneyi tekrarlamak ve Eco kabinde duyarlılığı artırmak için karar eşiğini eğitim katlarında ayarlamak.')

    h1('Kaynakça', True)
    for k in [
        '[1] T. J. Klein, “Airline Passenger Satisfaction,” Kaggle, 2020. [Çevrimiçi]. Erişim: https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction',
        '[2] E. Doğan ve A. Bozkurt, “Airline Passenger Satisfaction in the Digital Era: An Analysis Using Random Forest,” Journal of Aviation, cilt 10, sayı 2, ss. 301–308, 2026, doi: 10.30518/jav.1887960.',
        '[3] I. Mittal, A. Kedia, A. Nalini, A. Sharma, S. Jain ve M. K. Gourisaria, “Predicting Airline Passenger Satisfaction Using Machine Learning: A Comparative Evaluation,” 2026 5th Int. Conf. on Sentiment Analysis and Deep Learning (ICSADL), 2026, ss. 1109–1115, doi: 10.1109/ICSADL67539.2026.11451771.',
        '[4] F. Pedregosa ve ark., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, cilt 12, ss. 2825–2830, 2011.',
        '[5] L. Breiman, “Random Forests,” Machine Learning, cilt 45, ss. 5–32, 2001, doi: 10.1023/A:1010933404324.']:
        p(k)

    h1('Ek A. Veri sözlüğü', True)
    d = csv('sozluk')
    d['Eksik % (eğitim)'] = [s(v, 2) for v in d['Eksik % (eğitim)']]
    tab(d.columns.tolist(), d.values.tolist(), 8, [4.4, 3.4, 1.8, 3.6, 1.8, 1.8])
    h1('Ek B. Seçilen göstergeler', True)
    for k, m in [('Ugur', 'Uğur Kaynar · ANOVA F'), ('Firudin', 'Firudin Mustafayev · Extra Trees önemi')]:
        names = (out / (k + '_secim.txt')).read_text(encoding='utf8').splitlines()
        h(f'{m} ({len(names)})')
        for run in p(' · '.join(names)).runs:
            run.font.size = Pt(9)

    file = Path(prefix + 'ProjectReport.docx')
    doc.save(file)
    if sys.platform == 'win32':
        import win32com.client
        try:
            app = win32com.client.DispatchEx('Word.Application')
        except Exception:
            print('Word açılamadı. DOCX kaydedildi; Word ile PDF olarak dışa aktarın.')
            return
        try:
            word = app.Documents.Open(str(file.resolve()), ReadOnly=True)
            word.ExportAsFixedFormat(str(file.with_suffix('.pdf').resolve()), 17)
            word.Close(False)
            print('Rapor DOCX ve PDF olarak kaydedildi.')
        finally:
            app.Quit()


if __name__ == '__main__':
    yaz()
