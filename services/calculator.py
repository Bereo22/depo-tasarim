"""
Maliyet ve malzeme hesaplama servisi
"""
import math
from models import (
    TasarimGirdisi, 
    HesaplamaYanit, 
    MalzemeKalemi, 
    YapiOzeti,
    CatiTipi,
    DepoTipi,
    CatiKaplamaTipi
)


class YapiHesaplayici:
    """Yapı malzeme ve maliyet hesaplama sınıfı"""
    
    def __init__(self, girdi: TasarimGirdisi):
        self.girdi = girdi
        self.yapi = girdi.yapi
        self.metal = girdi.metal
        self.kaplama = girdi.kaplama
        self.diger = girdi.diger
        
    def hesapla(self) -> HesaplamaYanit:
        """Ana hesaplama fonksiyonu"""
        malzemeler = []
        notlar = []
        
        # 1. Dikey direkler (yan + ön/arka birleşik)
        direk_kalemi = self._direk_hesapla()
        malzemeler.append(direk_kalemi)
        
        # 2. Flanşlar Alt (zemin bağlantı parçaları)
        flans_alt_kalemi = self._flans_alt_hesapla()
        malzemeler.append(flans_alt_kalemi)
        
        # 2b. Flanşlar Üst (direk üstü - %1 uzunluk)
        flans_ust_kalemi = self._flans_ust_hesapla()
        malzemeler.append(flans_ust_kalemi)
        
        # 3. Yatay bağlantılar (üst ve alt) - SADECE KAPALI DEPODA
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            yatay_kalemi = self._yatay_baglanti_hesapla()
            malzemeler.append(yatay_kalemi)
        
        # 4. Boy yönü bağlantı direkleri (yan yana direkleri bağlayan) - SADECE KAPALI DEPODA
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            boy_baglanti_kalemi = self._boy_yonu_baglanti_hesapla()
            malzemeler.append(boy_baglanti_kalemi)
        
        # 5. Petek Kirişler (çatı)
        petek_kalemi, petek_notu = self._petek_kiris_hesapla()
        malzemeler.append(petek_kalemi)
        if petek_notu:
            notlar.append(petek_notu)
        
        # 5b. NPİ Destekleri (çatı orta destek)
        npi_kalemi = self._npi_hesapla()
        malzemeler.append(npi_kalemi)
        
        # 5c. Çatı Üstü Profiller (petek kirişler arası)
        cati_ustu_profil_kalemi = self._cati_ustu_profil_hesapla()
        malzemeler.append(cati_ustu_profil_kalemi)
        
        # 6. Köşebentler (çapraz destek - hem açık hem kapalı depoda)
        kosebent_kalemi = self._kosebent_hesapla()
        malzemeler.append(kosebent_kalemi)
        notlar.append(f"{self.yapi.depo_tipi.value.title()} depo: Yan ve arka cephelerde çapraz köşebent destekleri eklendi")
        
        # 6. Direkler arası ara bağlantılar (kapalı depo ise - yeşil çizgiler)
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            ara_baglanti_kalemi = self._ara_baglanti_hesapla()
            malzemeler.append(ara_baglanti_kalemi)
            notlar.append(f"Kapalı depo: {self.yapi.ara_baglanti_mesafesi}m aralıklarla ara bağlantılar eklendi")
        
        # 7. Sandwich panel
        panel_kalemi = self._panel_hesapla()
        malzemeler.append(panel_kalemi)
        
        # 7b. Mahya (çatı tepe profili - panel kesişim noktaları)
        mahya_kalemi = self._mahya_hesapla()
        malzemeler.append(mahya_kalemi)
        
        # 8. Vidalar - Direkler arası (sadece kapalı depoda)
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            vida_direk_kalemi = self._vida_direkler_arasi_hesapla()
            malzemeler.append(vida_direk_kalemi)
        
        # 9. Vidalar - Çatı (her depo tipinde)
        vida_cati_kalemi = self._vida_cati_hesapla()
        malzemeler.append(vida_cati_kalemi)
        
        # 9b. Semer Panel (vida ile birlikte kullanılırsa)
        if self.diger.semer_panel_kullan:
            # Toplam vida sayısını hesapla
            toplam_vida_sayisi = 0
            if self.yapi.depo_tipi == DepoTipi.KAPALI:
                toplam_vida_sayisi += vida_direk_kalemi.quantity
            toplam_vida_sayisi += vida_cati_kalemi.quantity
            
            # Semer panel ekle (vida sayısı kadar)
            semer_panel_kalemi = MalzemeKalemi(
                name="Semer Panel (Vida Koruma Parçası)",
                quantity=toplam_vida_sayisi,
                total_length_m=None,
                unit_price=self.diger.semer_panel_birim_fiyat,
                total_price=round(toplam_vida_sayisi * self.diger.semer_panel_birim_fiyat, 2)
            )
            malzemeler.append(semer_panel_kalemi)
        
        # 10. Dış yüzey işlemleri (boya, elektrot vb.)
        dis_yuzey_malzemeleri = self._dis_yuzey_malzemeleri_hesapla()
        malzemeler.extend(dis_yuzey_malzemeleri)
        
        # 11. Sabit malzemeler
        sabit_malzemeler = self._sabit_malzemeler()
        malzemeler.extend(sabit_malzemeler)
        
        # Malzeme toplamı (KDV hariç)
        malzeme_toplam = sum(m.total_price for m in malzemeler)
        
        # %20 KDV hesapla
        kdv_oran = 0.20
        kdv_tutar = malzeme_toplam * kdv_oran
        kdv_dahil_toplam = malzeme_toplam + kdv_tutar
        
        # İşçilik hesapla (KDV dahil tutar üzerinden)
        iscilik_yuzdesi = self.girdi.iscilik_yuzdesi
        iscilik_tutar = kdv_dahil_toplam * (iscilik_yuzdesi / 100)
        
        # Genel toplam
        toplam_maliyet = kdv_dahil_toplam + iscilik_tutar
        
        # Yanıt oluştur
        return HesaplamaYanit(
            structure_summary=YapiOzeti(
                type=self.yapi.yapi_tipi.value.title(),
                dimensions=f"{self.yapi.en}x{self.yapi.boy}x{self.yapi.yukseklik} m"
            ),
            materials=malzemeler,
            malzeme_toplam=round(malzeme_toplam, 2),
            kdv_tutar=round(kdv_tutar, 2),
            kdv_dahil_toplam=round(kdv_dahil_toplam, 2),
            iscilik_yuzdesi=iscilik_yuzdesi,
            iscilik_tutar=round(iscilik_tutar, 2),
            total_cost=round(toplam_maliyet, 2),
            notes=notlar
        )
    
    def _direk_hesapla(self) -> MalzemeKalemi:
        """Dikey direk hesaplama (Yan + Ön/Arka birleşik)"""
        # ========== YAN DİREKLER (2 kenar) ==========
        bir_kenardaki_direk = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        yan_direk_sayisi = bir_kenardaki_direk * 2
        yan_toplam_uzunluk = yan_direk_sayisi * self.yapi.yukseklik
        yan_toplam_fiyat = yan_toplam_uzunluk * self.metal.direk_birim_fiyat
        
        # ========== ÖN/ARKA ARA DİREKLER ==========
        on_direk_sayisi = self.yapi.on_direk_sayisi or 0
        arka_direk_sayisi = self.yapi.arka_direk_sayisi or 0
        on_arka_direk_sayisi = on_direk_sayisi + arka_direk_sayisi
        
        on_arka_toplam_uzunluk = 0
        on_arka_toplam_fiyat = 0
        
        if on_arka_direk_sayisi > 0:
            SABIT_CATI_YUKSEKLIK = 1.3
            en_yari = self.yapi.en / 2
            
            # Direk aralığını hesapla (eğer verilmemişse)
            # Aralık = en / (direk_sayisi + 1) - çünkü direklerin arasındaki mesafe
            if self.yapi.on_arka_direk_araligi:
                on_arka_araligi = self.yapi.on_arka_direk_araligi
            else:
                # En fazla direk sayısına göre aralık hesapla
                max_direk = max(on_direk_sayisi, arka_direk_sayisi)
                on_arka_araligi = self.yapi.en / (max_direk + 1)
            
            # ÖN CEPHE direkleri
            if on_direk_sayisi > 0:
                for i in range(1, on_direk_sayisi + 1):
                    x = i * on_arka_araligi
                    if x <= en_yari:
                        cati_ekstra = (x / en_yari) * SABIT_CATI_YUKSEKLIK
                    else:
                        cati_ekstra = ((self.yapi.en - x) / en_yari) * SABIT_CATI_YUKSEKLIK
                    direk_yukseklik = self.yapi.yukseklik + cati_ekstra
                    on_arka_toplam_uzunluk += direk_yukseklik
            
            # ARKA CEPHE direkleri
            if arka_direk_sayisi > 0:
                for i in range(1, arka_direk_sayisi + 1):
                    x = i * on_arka_araligi
                    if x <= en_yari:
                        cati_ekstra = (x / en_yari) * SABIT_CATI_YUKSEKLIK
                    else:
                        cati_ekstra = ((self.yapi.en - x) / en_yari) * SABIT_CATI_YUKSEKLIK
                    direk_yukseklik = self.yapi.yukseklik + cati_ekstra
                    on_arka_toplam_uzunluk += direk_yukseklik
            
            on_arka_toplam_fiyat = on_arka_toplam_uzunluk * self.metal.direk_birim_fiyat
        
        # ========== BİRLEŞİK SONUÇ ==========
        toplam_direk_sayisi = yan_direk_sayisi + on_arka_direk_sayisi
        toplam_uzunluk = yan_toplam_uzunluk + on_arka_toplam_uzunluk
        toplam_fiyat = yan_toplam_fiyat + on_arka_toplam_fiyat
        
        # İsim detaylı
        name_parts = [f"Yan: {yan_direk_sayisi}"]
        if on_direk_sayisi > 0:
            name_parts.append(f"Ön: {on_direk_sayisi}")
        if arka_direk_sayisi > 0:
            name_parts.append(f"Arka: {arka_direk_sayisi}")
        
        name = f"Dikey Direk ({self.metal.dikey_direk_profili}) - {' + '.join(name_parts)} adet"
        
        return MalzemeKalemi(
            name=name,
            quantity=toplam_direk_sayisi,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.direk_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    def _flans_alt_hesapla(self) -> MalzemeKalemi:
        """Alt flanş hesaplama (her direğin altında - zemin)"""
        # Yan direkleri
        direkler_bir_yan = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        toplam_direk = direkler_bir_yan * 2  # İki yan
        
        # Ön/arka ara direkleri ekle
        on_direk = self.yapi.on_direk_sayisi or 0
        arka_direk = self.yapi.arka_direk_sayisi or 0
        if on_direk > 0 or arka_direk > 0:
            toplam_direk += on_direk + arka_direk
        
        # Her direk için 1 flanş
        flans_sayisi = toplam_direk
        toplam_fiyat = flans_sayisi * self.metal.flans_alt_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Flanş Alt - Zemin Bağlantısı ({self.metal.flans_alt_boyutu})",
            quantity=flans_sayisi,
            total_length_m=None,
            unit_price=self.metal.flans_alt_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _flans_ust_hesapla(self) -> MalzemeKalemi:
        """Üst flanş hesaplama (her direğin üstünde - %1 uzunluk)"""
        # Yan direkleri
        direkler_bir_yan = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        toplam_direk = direkler_bir_yan * 2  # İki yan
        
        # Ön/arka ara direkleri ekle
        on_direk = self.yapi.on_direk_sayisi or 0
        arka_direk = self.yapi.arka_direk_sayisi or 0
        if on_direk > 0 or arka_direk > 0:
            toplam_direk += on_direk + arka_direk
        
        # Her direk için 1 üst flanş
        flans_sayisi = toplam_direk
        toplam_fiyat = flans_sayisi * self.metal.flans_ust_birim_fiyat
        
        # Üst flanş uzunluğu = direk yüksekliğinin %1'i
        ust_flans_uzunluk = self.yapi.yukseklik * 0.01
        
        return MalzemeKalemi(
            name=f"Flanş Üst - Direk Üstü ({self.metal.flans_ust_boyutu}, {ust_flans_uzunluk:.2f}m)",
            quantity=flans_sayisi,
            total_length_m=None,
            unit_price=self.metal.flans_ust_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _yatay_baglanti_hesapla(self) -> MalzemeKalemi:
        """Yatay bağlantı profili hesaplama (çevre üst ve alt)"""
        # Tüm çevrede üst + alt bağlantı
        # Ön ve arka cephede (en yönü): 2 kenar × 2 seviye (üst/alt)
        kisa_kenar_uzunluk = self.yapi.en * 2 * 2
        
        # Uzun kenarlar (boy yönü): 2 kenar × 2 seviye (üst/alt)
        uzun_kenar_uzunluk = self.yapi.boy * 2 * 2
        
        toplam_uzunluk = uzun_kenar_uzunluk + kisa_kenar_uzunluk
        
        # Adet sayısı (her bir çubuk)
        adet = 8  # 4 kenar × 2 seviye
        
        toplam_fiyat = toplam_uzunluk * self.metal.yatay_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Yatay Bağlantı - Üst/Alt Çevre ({self.metal.yatay_baglanti_profili})",
            quantity=adet,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.yatay_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _boy_yonu_baglanti_hesapla(self) -> MalzemeKalemi:
        """Boy yönünde yan yana direkleri birbirine bağlayan profiller (dış cephede)"""
        # Her kenarda yan yana direklerin arasında bağlantı
        # Bir kenardaki direk sayısı - 1 = bağlantı sayısı (arada kalanlar)
        bir_kenardaki_direk = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        bir_kenardaki_baglanti = bir_kenardaki_direk - 1
        
        # İki kenar (sağ ve sol dış cephe)
        toplam_baglanti_sayisi = bir_kenardaki_baglanti * 2
        
        # Her bağlantı direk aralığı kadar (boy yönünde yan yana direkleri bağlar)
        toplam_uzunluk = toplam_baglanti_sayisi * self.yapi.direk_araligi
        
        toplam_fiyat = toplam_uzunluk * self.metal.yatay_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Dış Cephe Direk Bağlantıları - Siyah ({self.metal.yatay_baglanti_profili})",
            quantity=toplam_baglanti_sayisi,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.yatay_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _ara_baglanti_hesapla(self) -> MalzemeKalemi:
        """Direkler arası ara bağlantılar (kapalı depo için - h mesafesi ile)"""
        # Kaç seviye olacak: yükseklik / ara_baglanti_mesafesi
        seviye_sayisi = math.ceil(self.yapi.yukseklik / self.yapi.ara_baglanti_mesafesi)
        
        # Her seviyede:
        # - Boy yönünde: 2 adet (sağ ve sol kenar) × en uzunluğunda
        # - En yönünde: 2 adet (ön ve arka) × boy uzunluğunda
        
        # Bir seviyedeki toplam uzunluk
        bir_seviye_boy_yonu = 2 * self.yapi.en
        bir_seviye_en_yonu = 2 * self.yapi.boy
        bir_seviye_toplam = bir_seviye_boy_yonu + bir_seviye_en_yonu
        
        # Tüm seviyeler için toplam
        toplam_uzunluk = bir_seviye_toplam * seviye_sayisi
        toplam_adet = 4 * seviye_sayisi  # Her seviyede 4 çubuk
        
        toplam_fiyat = toplam_uzunluk * self.metal.yatay_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Direkler Arası Ara Bağlantılar - Yeşil (h={self.yapi.ara_baglanti_mesafesi}m)",
            quantity=toplam_adet,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.yatay_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _petek_kiris_hesapla(self) -> tuple[MalzemeKalemi, str]:
        """Petek kiriş hesaplama (6m parçalar, kg bazlı)"""
        # SABİT: Petek kirişler 6m parçalar halinde gelir
        PETEK_SABIT_BOY = 6.0  # metre
        
        # Karşılıklı direk çifti sayısı = boy / direk_araligi + 1
        karsilikli_cift_sayisi = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        
        # SABİT: Direk bitişi ile çatı tepesi arası yükseklik = 130 cm = 1.3 m
        SABIT_YUKSEKLIK = 1.3
        
        # Bir petek kiriş uzunluğu (hipotenüs) = √(130² + (en/2)²) 
        yarim_en = self.yapi.en / 2
        bir_petek_uzunluk = math.sqrt((SABIT_YUKSEKLIK ** 2) + (yarim_en ** 2))
        
        # Toplam gereken uzunluk (iki taraf × direk çifti sayısı)
        toplam_gereken_uzunluk = 2 * bir_petek_uzunluk * karsilikli_cift_sayisi
        
        # Kaç adet 6m'lik kiriş gerekir? (yukarı yuvarla)
        gerekli_adet = math.ceil(toplam_gereken_uzunluk / PETEK_SABIT_BOY)
        
        # Toplam uzunluk (6m'lik parçalar)
        toplam_uzunluk = gerekli_adet * PETEK_SABIT_BOY
        
        # Toplam ağırlık (kg)
        # Her 6m kiriş = petek_kiris_kg_6m kg
        toplam_kg = gerekli_adet * self.metal.petek_kiris_kg_6m
        
        # Toplam fiyat (kg × fiyat)
        toplam_fiyat = toplam_kg * self.metal.petek_kiris_birim_fiyat
        
        # Açı hesaplama (bilgilendirme için)
        aci_derece = math.degrees(math.atan(SABIT_YUKSEKLIK / yarim_en))
        
        notu = f"Petek kiriş: {gerekli_adet} adet × 6m (toplam {toplam_uzunluk:.0f}m), gereken: {toplam_gereken_uzunluk:.2f}m, ağırlık: {toplam_kg:.1f}kg, eğim: {aci_derece:.1f}°"
        
        return (
            MalzemeKalemi(
                name=f"Petek Kiriş - Çatı ({self.metal.petek_kiris_profili}) - {toplam_kg:.1f}kg",
                quantity=gerekli_adet,
                total_length_m=round(toplam_uzunluk, 2),
                unit_price=self.metal.petek_kiris_birim_fiyat,
                total_price=round(toplam_fiyat, 2)
            ),
            notu
        )
    
    def _npi_hesapla(self) -> MalzemeKalemi:
        """NPİ destek demiri hesaplama - SABİT 6m parçalar, kg bazlı"""
        # NPİ SABİT 6m parçalar halinde gelir
        NPI_SABIT_BOY = 6.0  # metre
        
        # Her karşılıklı direk çifti için 1 NPİ
        karsilikli_cift_sayisi = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        npi_sayisi = karsilikli_cift_sayisi
        
        # Toplam uzunluk (her NPİ 6m)
        toplam_uzunluk = npi_sayisi * NPI_SABIT_BOY
        
        # Toplam ağırlık (kg)
        # Her 6m NPİ = npi_kg_6m kg
        toplam_kg = npi_sayisi * self.metal.npi_kg_6m
        
        # Toplam fiyat (kg × fiyat)
        toplam_fiyat = toplam_kg * self.metal.npi_birim_fiyat
        
        return MalzemeKalemi(
            name=f"NPİ Yatay Bağlantı - 6m ({self.metal.npi_profili}) - {toplam_kg:.0f}kg",
            quantity=npi_sayisi,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.npi_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _kosebent_hesapla(self) -> MalzemeKalemi:
        """Köşebent hesaplama (çapraz destek - 6m parçalar, kg bazlı) - YAN + ARKA CEPHELER BİRLEŞİK"""
        # Köşebent SABİT 6m parçalar halinde gelir
        KOSEBENT_SABIT_BOY = 6.0  # metre
        
        # ========== YAN CEPHELER ==========
        # Bir yandaki açıklık sayısı
        direkler_bir_yan = math.ceil(self.yapi.boy / self.yapi.direk_araligi) + 1
        aciklik_sayisi = direkler_bir_yan - 1
        
        # Bir dolu bir boş pattern: ilk açıklıktan başlayarak
        dolu_aciklik_sayisi = math.ceil(aciklik_sayisi / 2)
        
        # İki yan cephe (sol ve sağ)
        toplam_dolu_aciklik = dolu_aciklik_sayisi * 2
        
        # Her açıklıkta 2 köşebent (X deseni)
        yan_kosebent_cizgi_sayisi = toplam_dolu_aciklik * 2
        
        # Bir köşebent uzunluğu = köşegen (hipotenüs)
        # Dikey: yükseklik, Yatay: direk_araligi
        yan_bir_kosebent_uzunluk = math.sqrt(
            (self.yapi.yukseklik ** 2) + (self.yapi.direk_araligi ** 2)
        )
        
        # Yan cepheler toplam uzunluk
        yan_toplam_uzunluk = yan_kosebent_cizgi_sayisi * yan_bir_kosebent_uzunluk
        
        # ========== ARKA CEPHE ==========
        arka_direk_sayisi = self.yapi.arka_direk_sayisi or 0
        arka_toplam_uzunluk = 0
        
        if arka_direk_sayisi > 0:
            arka_araligi = self.yapi.en / (arka_direk_sayisi + 1)
            aciklik_sayisi = arka_direk_sayisi + 1
            
            # SADECE TEK SAYIDA ARALIK VARSA köşebent ekle
            if aciklik_sayisi % 2 == 1:  # TEK sayı
                dolu_aciklik_sayisi = (aciklik_sayisi - 1) // 2
                arka_kosebent_cizgi_sayisi = dolu_aciklik_sayisi * 2
                
                # Arka köşebent uzunluğu
                arka_bir_kosebent_uzunluk = math.sqrt(
                    (self.yapi.yukseklik ** 2) + (arka_araligi ** 2)
                )
                
                arka_toplam_uzunluk = arka_kosebent_cizgi_sayisi * arka_bir_kosebent_uzunluk
        
        # ========== TOPLAM ==========
        toplam_gereken_uzunluk = yan_toplam_uzunluk + arka_toplam_uzunluk
        
        # Kaç adet 6m'lik köşebent gerekir? (yukarı yuvarla)
        gerekli_adet = math.ceil(toplam_gereken_uzunluk / KOSEBENT_SABIT_BOY)
        
        # Toplam uzunluk (6m'lik parçalar)
        toplam_uzunluk = gerekli_adet * KOSEBENT_SABIT_BOY
        
        # Toplam ağırlık (kg)
        toplam_kg = gerekli_adet * self.metal.kosebent_kg_6m
        
        # Toplam fiyat (kg × fiyat)
        toplam_fiyat = toplam_kg * self.metal.kosebent_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Köşebent - Çapraz Destek ({self.metal.kosebent_profili}) - {toplam_kg:.0f}kg",
            quantity=gerekli_adet,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.kosebent_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _cati_ustu_profil_hesapla(self) -> MalzemeKalemi:
        """Çatı üstü profiller (petek kirişler arası - çatıyı kapatmak için)"""
        # SABİT: Profiller 6m parçalar halinde gelir
        PROFIL_SABIT_BOY = 6.0  # metre
        SABIT_CATI_YUKSEKLIK = 1.3  # metre
        
        # 1. Bir petek kiriş uzunluğu (hipotenüs)
        yarim_en = self.yapi.en / 2
        petek_kiris_uzunluk = math.sqrt(yarim_en**2 + SABIT_CATI_YUKSEKLIK**2)
        
        # 2. Petek kiriş boyunca kaç profil gerekli?
        # Ara bağlantı mesafesi aralıklarla yerleştirilecek
        profil_sayisi_bir_taraf = math.ceil(petek_kiris_uzunluk / self.yapi.ara_baglanti_mesafesi)
        
        # 3. Her profil uzunluğu = yapının boyu
        bir_profil_uzunluk = self.yapi.boy
        
        # 4. Toplam uzunluk (iki taraf: sol ve sağ petek kirişler)
        toplam_gereken_uzunluk = profil_sayisi_bir_taraf * bir_profil_uzunluk * 2
        
        # 5. Kaç adet 6m'lik profil gerekir? (yukarı yuvarla)
        gerekli_adet = math.ceil(toplam_gereken_uzunluk / PROFIL_SABIT_BOY)
        
        # 6. Toplam uzunluk (6m'lik parçalar)
        toplam_uzunluk = gerekli_adet * PROFIL_SABIT_BOY
        
        # 7. Toplam fiyat
        toplam_fiyat = toplam_uzunluk * self.metal.yatay_birim_fiyat
        
        return MalzemeKalemi(
            name=f"Çatı Üstü Profiller ({self.metal.yatay_baglanti_profili}) - {profil_sayisi_bir_taraf}×2 sıra",
            quantity=gerekli_adet,
            total_length_m=round(toplam_uzunluk, 2),
            unit_price=self.metal.yatay_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _panel_hesapla(self) -> MalzemeKalemi:
        """Sandwich panel alan hesaplama"""
        # SABİT ÇATI YÜKSEKLİĞİ (direk üstünden çatı tepe noktasına)
        SABIT_CATI_YUKSEKLIK = 1.3  # metre
        
        # Yan cepheler (2 adet): boy × yükseklik
        # NOT: Sadece kapalı depo için yan cepheler kaplanır
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            yan_cephe_alan = 2 * (self.yapi.boy * self.yapi.yukseklik)
        else:
            yan_cephe_alan = 0  # Açık depoda yan cepheler kaplanmaz
        
        # Ön/arka cepheler (2 adet): en × yükseklik + üçgen çatı alanı
        # Dikdörtgen alan (sadece kapalı depo için)
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            on_arka_dikdortgen = 2 * (self.yapi.en * self.yapi.yukseklik)
        else:
            on_arka_dikdortgen = 0
        
        # Üçgen alan (çatı kısmı - ön ve arka): 2 adet
        ucgen_alan = 2 * (0.5 * self.yapi.en * SABIT_CATI_YUKSEKLIK)
        
        # ÇATI ALANI (Hipotenüs kullanarak - DOĞRU HESAPLAMA)
        # Çatının bir yan uzunluğu (hipotenüs):
        # hipotenüs = sqrt((en/2)² + (sabit_yükseklik)²)
        yarim_en = self.yapi.en / 2
        hipotenus = math.sqrt(yarim_en**2 + SABIT_CATI_YUKSEKLIK**2)
        
        # Çatı alanı: 2 taraf × boy × hipotenüs
        cati_alan = 2 * self.yapi.boy * hipotenus
        
        # Toplam alan
        toplam_alan = yan_cephe_alan + on_arka_dikdortgen + ucgen_alan + cati_alan
        toplam_fiyat = toplam_alan * self.kaplama.panel_birim_fiyat
        
        # Panel adeti hesaplama (genişlik 1m sabit)
        # Çatı: boy × 2 (iki taraf)
        cati_panel_adeti = math.ceil(self.yapi.boy) * 2
        
        # Yan cepheler: boy × 2 (iki yan) - sadece kapalı depoda
        yan_panel_adeti = 0
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            yan_panel_adeti = math.ceil(self.yapi.boy) * 2
        
        # Ön/arka cepheler: en × 2 (iki cephe) - sadece kapalı depoda
        on_arka_panel_adeti = 0
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            on_arka_panel_adeti = math.ceil(self.yapi.en) * 2
        
        # Toplam panel adeti
        toplam_panel_adeti = cati_panel_adeti + yan_panel_adeti + on_arka_panel_adeti
        
        # Bir panel uzunluğu (çatı için) = petek kiriş uzunluğu + sarkma payı
        # Petek kiriş uzunluğu = sqrt((cati_yukseklik)² + (en/2)²)
        SABIT_CATI_YUKSEKLIK = 1.3
        yarim_en = self.yapi.en / 2
        petek_uzunluk = math.sqrt((SABIT_CATI_YUKSEKLIK ** 2) + (yarim_en ** 2))
        panel_uzunluk = petek_uzunluk + (self.yapi.cati_sarkma_payi or 0)
        
        kaplama_adi = "Sandwich Panel" if self.kaplama.cati_kaplama_tipi == "sandwich panel" else "Saç Kaplama"
        
        return MalzemeKalemi(
            name=f"{kaplama_adi} ({self.kaplama.panel_kalinlik}mm) - {panel_uzunluk:.2f}m/adet",
            quantity=toplam_panel_adeti,
            total_area_m2=round(toplam_alan, 2),
            unit_price=self.kaplama.panel_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _mahya_hesapla(self) -> MalzemeKalemi:
        """Mahya hesaplama (çatı tepe profili - panel kesişim noktaları)"""
        # Sandwich panel genişliği: 1 metre
        # Her 1 metre boyda bir panel kesişimi = 1 mahya
        # Mahya sayısı = boy / 1m = boy (metre cinsinden)
        PANEL_GENISLIK = 1.0  # metre
        
        mahya_sayisi = math.ceil(self.yapi.boy / PANEL_GENISLIK)
        
        toplam_fiyat = mahya_sayisi * self.kaplama.mahya_birim_fiyat
        
        return MalzemeKalemi(
            name="Mahya (Çatı Tepe Profili)",
            quantity=mahya_sayisi,
            total_length_m=None,
            unit_price=self.kaplama.mahya_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _vida_direkler_arasi_hesapla(self) -> MalzemeKalemi:
        """Direkler arası vida hesaplama (sadece kapalı depo)"""
        # Her 1 metre boyda, yükseklik / ara_baglanti_mesafesi kadar profil var
        profil_sayisi_per_metre = math.ceil(self.yapi.yukseklik / self.yapi.ara_baglanti_mesafesi)
        
        # Her profile 3 vida
        vida_per_metre = profil_sayisi_per_metre * 3
        
        # Toplam boy için
        toplam_vida = vida_per_metre * self.yapi.boy
        
        # Vida birim fiyatı
        toplam_fiyat = toplam_vida * self.diger.vida_birim_fiyat
        
        return MalzemeKalemi(
            name="Vida - Direkler Arası (Kapalı Depo)",
            quantity=int(toplam_vida),
            total_length_m=None,
            unit_price=self.diger.vida_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _vida_cati_hesapla(self) -> MalzemeKalemi:
        """Çatı üstü profiller için vida hesaplama"""
        # X ekseninde kaç profil var? (ara_baglanti_mesafesi kadar boşluklu)
        # Sol yarım: 0'dan en/2'ye kadar
        sol_profil_sayisi = math.floor((self.yapi.en / 2) / self.yapi.ara_baglanti_mesafesi)
        # Sağ yarım: en/2'den en'e kadar
        sag_profil_sayisi = math.floor((self.yapi.en / 2) / self.yapi.ara_baglanti_mesafesi)
        toplam_profil = sol_profil_sayisi + sag_profil_sayisi
        
        # Her profil boy uzunluğunda, her 1 metre için 3 vida
        vida_per_profil = self.yapi.boy * 3
        
        # İki taraf (sol ve sağ petek kirişler)
        toplam_vida = toplam_profil * vida_per_profil * 2
        
        # Vida birim fiyatı
        toplam_fiyat = toplam_vida * self.diger.vida_birim_fiyat
        
        return MalzemeKalemi(
            name="Vida - Çatı Üstü Profiller",
            quantity=int(toplam_vida),
            total_length_m=None,
            unit_price=self.diger.vida_birim_fiyat,
            total_price=round(toplam_fiyat, 2)
        )
    
    def _dis_yuzey_malzemeleri_hesapla(self) -> list[MalzemeKalemi]:
        """Dış yüzey için boya, elektrot vb. hesaplama"""
        # Dış yüzey alanı = yan cepheler + ön/arka cepheler + çatı
        yan_cephe_alan = 2 * (self.yapi.boy * self.yapi.yukseklik)
        
        egim_acisi_rad = math.radians(self.yapi.cati_egim_acisi)
        cati_yuksekligi = (self.yapi.en / 2) * math.tan(egim_acisi_rad)
        
        on_arka_dikdortgen = 2 * (self.yapi.en * self.yapi.yukseklik)
        ucgen_alan = 2 * (0.5 * self.yapi.en * cati_yuksekligi)
        
        if self.yapi.cati_tipi == CatiTipi.TEK_EGIMLI:
            cati_alan = self.yapi.boy * (self.yapi.en / math.cos(egim_acisi_rad))
        else:
            yarim_en = self.yapi.en / 2
            bir_taraf_genislik = yarim_en / math.cos(egim_acisi_rad)
            cati_alan = 2 * self.yapi.boy * bir_taraf_genislik
        
        toplam_dis_yuzey = yan_cephe_alan + on_arka_dikdortgen + ucgen_alan + cati_alan
        
        # Her 350 m² için 1 set
        set_sayisi = math.ceil(toplam_dis_yuzey / 350)
        
        malzemeler = [
            MalzemeKalemi(
                name=f"Antipas (Teneke) - {toplam_dis_yuzey:.2f}m²",
                quantity=set_sayisi,
                total_area_m2=round(toplam_dis_yuzey, 2),
                unit_price=self.diger.antipas_birim_fiyat,
                total_price=set_sayisi * self.diger.antipas_birim_fiyat
            ),
            MalzemeKalemi(
                name=f"Tiner (Teneke) - {toplam_dis_yuzey:.2f}m²",
                quantity=set_sayisi,
                total_area_m2=round(toplam_dis_yuzey, 2),
                unit_price=self.diger.tiner_birim_fiyat,
                total_price=set_sayisi * self.diger.tiner_birim_fiyat
            ),
            MalzemeKalemi(
                name=f"Boya (Teneke) - {toplam_dis_yuzey:.2f}m²",
                quantity=set_sayisi,
                total_area_m2=round(toplam_dis_yuzey, 2),
                unit_price=self.diger.boya_birim_fiyat,
                total_price=set_sayisi * self.diger.boya_birim_fiyat
            ),
            MalzemeKalemi(
                name=f"Elektrot (Paket) - {toplam_dis_yuzey:.2f}m²",
                quantity=set_sayisi,
                total_area_m2=round(toplam_dis_yuzey, 2),
                unit_price=self.diger.elektrot_birim_fiyat,
                total_price=set_sayisi * self.diger.elektrot_birim_fiyat
            )
        ]
        
        return malzemeler
    
    def _sabit_malzemeler(self) -> list[MalzemeKalemi]:
        """Her inşaat için sabit malzemeler"""
        malzemeler = [
            MalzemeKalemi(
                name="Saplı Rulo",
                quantity=4,
                total_length_m=None,
                unit_price=self.diger.sapli_rulo_birim_fiyat,
                total_price=4 * self.diger.sapli_rulo_birim_fiyat
            ),
            MalzemeKalemi(
                name="Parmak Rulo Ucu",
                quantity=10,
                total_length_m=None,
                unit_price=self.diger.parmak_rulo_birim_fiyat,
                total_price=10 * self.diger.parmak_rulo_birim_fiyat
            ),
            MalzemeKalemi(
                name="Spiral Taş (Kutu)",
                quantity=1,
                total_length_m=None,
                unit_price=self.diger.spiral_tas_birim_fiyat,
                total_price=self.diger.spiral_tas_birim_fiyat
            )
        ]
        
        return malzemeler


def hesaplama_yap(girdi: TasarimGirdisi) -> HesaplamaYanit:
    """
    Dış API için hesaplama fonksiyonu
    
    Args:
        girdi: Kullanıcıdan alınan tasarım girdisi
        
    Returns:
        Malzeme listesi ve toplam maliyet
    """
    hesaplayici = YapiHesaplayici(girdi)
    return hesaplayici.hesapla()

