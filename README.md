
# 🏗️ Depo Tasarım UygulamasıÇelik depo tasarımı ve maliyet hesaplama web uygulaması. 3D görselleştirme, detaylı maliyet analizi ve özelleştirilebilir yapı seçenekleri sunar.## ✨ Özellikler- 🏗️ **3D İzometrik Görünüm**: Matplotlib ile gerçek zamanlı 3D çizim- 📐 **Kuşbakışı Plan Görünümü**: Detaylı 2D plan çizimi- 💰 **Detaylı Maliyet Analizi**: Malzeme ve işçilik hesaplamaları- 🔧 **Köşebent Seçim Sistemi**: İnteraktif SVG panel ile seçilebilir aralıklar- 🧱 **Lente Beton Uygulama**: Özelleştirilebilir yükseklikte beton kalıp- 📊 **Çatı Makası Destek Sistemi**: Ayarlanabilir çatı yüksekliği ve destekleri- 📥 **PNG Export**: Tasarım görselleri ve maliyet listesini indirme- ⚙️ **Özelleştirilebilir Parametreler**:   - Depo boyutları (en, boy, yükseklik)  - Direk aralıkları ve sayıları  - Panel tipleri ve renkleri  - NPI profil seçenekleri (80'lik, 100'lük, 120'lik)  - Yatay bağlantı profilleri  - Kapı ve pencere seçenekleri## 📸 Ekran Görüntüleri<div align="center">### 3D İzometrik Görünüm<img width="700" alt="izometrik-gorunum" src="https://github.com/user-attachments/assets/0736d046-f38c-4199-9af7-a22c691d5186" /><p><i>Deponun 3 boyutlu görselleştirmesi - Köşebentler, çatı makası ve lente beton detayları</i></p>---### Kuşbakışı Plan Görünümü<img width="700" alt="plan-gorunum" src="https://github.com/user-attachments/assets/4807b288-8438-41c1-83bd-12a75565c2c0" /><p><i>Yukarıdan görünüm - Direk konumları ve ölçüler</i></p>---### Maliyet Analizi<img width="700" alt="maliyet-analizi" src="https://github.com/user-attachments/assets/15cceb83-913e-4d5e-8bab-bf730223c8dd" /><p><i>Detaylı malzeme listesi ve maliyet hesaplaması</i></p></div>## 🚀 Kurulum### Gereksinimler- Python 3.8+- pip### Adımlar# Projeyi klonlayıngit clone https://github.com/Bereo22/depo-tasarim.gitcd depo-tasarim# Virtual environment oluşturunpython -m venv venv# Virtual environment'ı aktif edin# Windows (PowerShell):.\venv\Scripts\Activate.ps1# Windows (CMD):.\venv\Scripts\activate.bat# Linux/Mac:source venv/bin/activate# Bağımlılıkları yükleyinpip install -r requirements.txt## 💻 Çalıştırma# Sunucuyu başlatınpython main.pyTarayıcınızda açın: **http://localhost:8000**## 📋 Kullanım1. **Depo Bilgilerini Girin**:   - Depo tipi (Açık/Kapalı)   - Boyutlar (En, Boy, Yükseklik)   - Direk aralığı2. **Ara Direk Seçenekleri**:   - Ön ve arka ara direk sayıları   - Otomatik veya manuel aralık hesaplama3. **Panel ve Profil Seçimi**:   - Panel tipi (Sandviç, Trapez)   - Panel rengi   - NPI profil boyutu   - Yatay bağlantı aralığı4. **Köşebent ve Lente Beton** (Opsiyonel):   - İnteraktif panelden aralıkları seçin   - Lente beton yüksekliğini ayarlayın5. **Hesapla ve İndir**:   - "Hesapla" butonuna tıklayın   - İzometrik ve plan görünümlerini görüntüleyin   - Maliyet analizini inceleyin   - PNG olarak indirin## 🛠️ Teknolojiler### Backend- **FastAPI**: Modern, hızlı web framework- **Pydantic**: Veri doğrulama ve ayarlar yönetimi- **Matplotlib**: 3D ve 2D görselleştirme- **NumPy**: Matematiksel hesaplamalar### Frontend- **Vanilla JavaScript**: Hafif ve performanslı- **HTML5 & CSS3**: Modern UI/UX- **SVG**: İnteraktif seçim panelleri- **html2canvas**: PNG export## 📁 Proje Yapısı
💻 Çalıştırma
# Sunucuyu başlatınpython main.py` - Ana sayfa- `POST /api/hesapla` - Temel maliyet hesaplama- `POST /api/tam-rapor` - Detaylı rapor (3D görsel + maliyet)## 📊 Hesaplama Özellikleri- **Direk Hesaplama**: Optimum direk sayısı ve pozisyonları- **Panel Hesaplama**: Alan bazlı panel miktarı ve maliyeti- **Çatı Sistemi**: Petek kiriş ve NPI profil hesaplamaları- **Ara Bağlantılar**: Yatay profil uzunlukları ve sayıları- **Köşebent Sistemi**: Seçili aralıklara göre köşebent uzunlukları- **Lente Beton**: Görsel uygulama (maliyet hesabına dahil değil)## 🎨 ÖzelleştirmeFiyatları ve parametreleri `services/calculator.py` dosyasından güncelleyebilirsiniz:# Fiyat sabitleriDIREK_BIRIM_FIYAT = 850PANEL_M2_FIYAT = 1200NPI_METRE_FIYAT = 350# ... diğer fiyatlar## 📝 LisansMIT License - İstediğiniz gibi kullanabilir, değiştirebilir ve dağıtabilirsiniz.## 👨‍💻 GeliştiriciBerkant - 2026## 🤝 Katkıda Bulunma1. Fork edin2. Feature branch oluşturun (`git checkout -b feature/yeniOzellik`)3. Değişikliklerinizi commit edin (`git commit -m 'Yeni özellik eklendi'`)4. Branch'inizi push edin (`git push origin feature/yeniOzellik`)5. Pull Request açın## 📞 DestekSorularınız için Issue açabilirsiniz.---⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!
Tarayıcınızda açın: http://localhost:8000
📋 Kullanım
Depo Bilgilerini Girin:
Depo tipi (Açık/Kapalı)
Boyutlar (En, Boy, Yükseklik)
Direk aralığı
Ara Direk Seçenekleri:
Ön ve arka ara direk sayıları
Otomatik veya manuel aralık hesaplama
Panel ve Profil Seçimi:
Panel tipi (Sandviç, Trapez)
Panel rengi
NPI profil boyutu
Yatay bağlantı aralığı
Köşebent ve Lente Beton (Opsiyonel):
İnteraktif panelden aralıkları seçin
Lente beton yüksekliğini ayarlayın
Hesapla ve İndir:
"Hesapla" butonuna tıklayın
İzometrik ve plan görünümlerini görüntüleyin
Maliyet analizini inceleyin
PNG olarak indirin
🛠️ Teknolojiler
Backend
FastAPI: Modern, hızlı web framework
Pydantic: Veri doğrulama ve ayarlar yönetimi
Matplotlib: 3D ve 2D görselleştirme
NumPy: Matematiksel hesaplamalar
Frontend
Vanilla JavaScript: Hafif ve performanslı
HTML5 & CSS3: Modern UI/UX
SVG: İnteraktif seçim panelleri
html2canvas: PNG export
📁 Proje Yapısı
depo-tasarim/├── main.py                      # FastAPI sunucu ve API endpoint'leri├── models.py                    # Pydantic veri modelleri├── requirements.txt             # Python bağımlılıkları├── services/│   ├── calculator.py           # Maliyet hesaplama motoru│   └── designer.py             # 3D/2D çizim motoru├── static/│   ├── app.js                  # Ana frontend JavaScript│   ├── kosebent_selection.js   # Köşebent seçim paneli│   ├── lente_beton_selection.js # Lente beton seçim paneli│   ├── style.css               # Stil dosyası│   └── steel_interior.jpg      # Arka plan görseli├── templates/│   └── index.html              # Ana HTML şablonu└── README.md
🔧 API Endpoint'leri
GET / - Ana sayfa
POST /api/hesapla - Temel maliyet hesaplama
POST /api/tam-rapor - Detaylı rapor (3D görsel + maliyet)
📊 Hesaplama Özellikleri
Direk Hesaplama: Optimum direk sayısı ve pozisyonları
Panel Hesaplama: Alan bazlı panel miktarı ve maliyeti
Çatı Sistemi: Petek kiriş ve NPI profil hesaplamaları
Ara Bağlantılar: Yatay profil uzunlukları ve sayıları
Köşebent Sistemi: Seçili aralıklara göre köşebent uzunlukları
Lente Beton: Görsel uygulama (maliyet hesabına dahil değil)
🎨 Özelleştirme
Fiyatları ve parametreleri services/calculator.py dosyasından güncelleyebilirsiniz:
# Fiyat sabitleriDIREK_BIRIM_FIYAT = 850PANEL_M2_FIYAT = 1200NPI_METRE_FIYAT = 350# ... diğer fiyatlar
📝 Lisans
MIT License - İstediğiniz gibi kullanabilir, değiştirebilir ve dağıtabilirsiniz.
👨‍💻 Geliştirici
Berkant - 2026
🤝 Katkıda Bulunma
Fork edin
Feature branch oluşturun (git checkout -b feature/yeniOzellik)
Değişikliklerinizi commit edin (git commit -m 'Yeni özellik eklendi')
Branch'inizi push edin (git push origin feature/yeniOzellik)
Pull Request açın
📞 Destek
Sorularınız için Issue açabilirsiniz.
⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!
