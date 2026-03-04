"""
Yapı tasarımı görselleştirme servisi
"""
import math
import io
import base64
from typing import Tuple
import matplotlib
matplotlib.use('Agg')  # GUI olmadan çalışması için
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

from models import TasarimGirdisi, CatiTipi, DepoTipi


class YapiTasarimci:
    """Yapı 2D ve 3D görselleştirme sınıfı"""
    
    def __init__(self, girdi: TasarimGirdisi):
        self.girdi = girdi
        self.yapi = girdi.yapi
        
        # Direk pozisyonlarını önceden hesapla
        self.direk_pozisyonlari = self._direk_pozisyonlarini_hesapla()
    
    def _direk_pozisyonlarini_hesapla(self):
        """Direk pozisyonlarını hesapla"""
        boy = self.yapi.boy
        direk_araligi = self.yapi.direk_araligi
        
        direk_pozisyonlari = []
        pozisyon = 0
        while pozisyon <= boy:
            direk_pozisyonlari.append(pozisyon)
            pozisyon += direk_araligi
        
        # Son noktaya mutlaka direk
        if direk_pozisyonlari[-1] < boy:
            direk_pozisyonlari.append(boy)
        
        return direk_pozisyonlari
        
    def izometrik_cizim_olustur(self) -> str:
        """
        3D izometrik görünüm oluşturur ve base64 string döner
        
        Returns:
            Base64 encoded PNG görsel
        """
        fig = plt.figure(figsize=(12, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        # Yapı köşeleri
        en = self.yapi.en
        boy = self.yapi.boy
        yukseklik = self.yapi.yukseklik
        
        # Çatı yüksekliği hesaplama - SABİT 130cm
        SABIT_CATI_YUKSEKLIK = 1.3
        toplam_yukseklik = yukseklik + SABIT_CATI_YUKSEKLIK
        
        # Zemin dikdörtgeni
        zemin_vertices = [
            [0, 0, 0],
            [en, 0, 0],
            [en, boy, 0],
            [0, boy, 0]
        ]
        
        # Duvar üst kenarları
        duvar_ust_vertices = [
            [0, 0, yukseklik],
            [en, 0, yukseklik],
            [en, boy, yukseklik],
            [0, boy, yukseklik]
        ]
        
        # Çatı tepesi - Petek kiriş sistemi (orta çizgi)
        cati_tepe_vertices = [
            [en/2, 0, toplam_yukseklik],
            [en/2, boy, toplam_yukseklik]
        ]
        
        # Duvarları çiz
        self._duvar_ciz(ax, zemin_vertices, duvar_ust_vertices)
        
        # Lente betonu çiz (varsa)
        if self.yapi.lente_beton_kullan:
            self._lente_beton_ciz(ax)
        
        # Çatıyı çiz
        self._cati_ciz(ax, duvar_ust_vertices, cati_tepe_vertices)
        
        # Petek kirişleri ve NPİ desteklerini çiz
        self._petek_kiris_ciz(ax, yukseklik, toplam_yukseklik)
        
        # Köşebentleri çiz (isteğe bağlı)
        if self.yapi.kosebent_kullan:
            self._kosebent_ciz(ax, yukseklik)
            self._on_arka_kosebent_ciz(ax, yukseklik)
            self._cati_kosebent_ciz(ax, yukseklik, toplam_yukseklik)
        
        # Çatı üstü profilleri çiz
        self._cati_ustu_profil_ciz(ax, yukseklik, toplam_yukseklik)
        
        # Direkleri çiz
        self._direkler_ciz(ax, yukseklik)
        
        # Ön/arka ara direkleri çiz (eğimli yükseklikle)
        on_direk = self.yapi.on_direk_sayisi or 0
        arka_direk = self.yapi.arka_direk_sayisi or 0
        if on_direk > 0 or arka_direk > 0:
            self._on_arka_direkler_ciz(ax, yukseklik, toplam_yukseklik)
        
        # Flanşları çiz (sarı noktalar - zemin)
        self._flanslar_ciz(ax)
        
        # Boy yönü bağlantılarını çiz (görsel olarak gizli - hesaplamada var)
        # self._boy_yonu_baglanti_ciz(ax, yukseklik)
        
        # Direkler arası ara bağlantılar (yeşil - kapalı depo ise)
        if self.yapi.depo_tipi == DepoTipi.KAPALI:
            self._ara_baglanti_ciz(ax, yukseklik)
        
        # Eksen ayarları
        ax.set_xlabel('En (m)', fontsize=10, labelpad=10)
        ax.set_ylabel('Boy (m)', fontsize=10, labelpad=10)
        ax.set_zlabel('Yükseklik (m)', fontsize=10, labelpad=10)
        
        max_dim = max(en, boy, toplam_yukseklik)
        ax.set_xlim([0, max_dim])
        ax.set_ylim([0, max_dim])
        ax.set_zlim([0, max_dim])
        
        # Görünüm açısı
        ax.view_init(elev=25, azim=45)
        
        # Başlık
        plt.title(
            f"{self.yapi.yapi_tipi.value.title()} - {en}x{boy}x{yukseklik}m\n"
            f"Çatı: {self.yapi.cati_tipi.value.title()} ({self.yapi.cati_egim_acisi}°)",
            fontsize=14,
            fontweight='bold'
        )
        
        plt.tight_layout()
        
        # Base64'e çevir
        return self._fig_to_base64(fig)
    
    def _duvar_ciz(self, ax, zemin_vertices, duvar_ust_vertices):
        """Duvarları çiz"""
        # Ön duvar
        on_duvar = [
            zemin_vertices[0],
            zemin_vertices[1],
            duvar_ust_vertices[1],
            duvar_ust_vertices[0]
        ]
        
        # Arka duvar
        arka_duvar = [
            zemin_vertices[2],
            zemin_vertices[3],
            duvar_ust_vertices[3],
            duvar_ust_vertices[2]
        ]
        
        # Sol duvar
        sol_duvar = [
            zemin_vertices[0],
            zemin_vertices[3],
            duvar_ust_vertices[3],
            duvar_ust_vertices[0]
        ]
        
        # Sağ duvar
        sag_duvar = [
            zemin_vertices[1],
            zemin_vertices[2],
            duvar_ust_vertices[2],
            duvar_ust_vertices[1]
        ]
        
        # Duvarları çiz
        duvarlar = [on_duvar, arka_duvar, sol_duvar, sag_duvar]
        duvar_collection = Poly3DCollection(
            duvarlar, 
            alpha=0.3, 
            facecolor='lightblue', 
            edgecolor='none',
            linewidth=0
        )
        ax.add_collection3d(duvar_collection)
    
    def _cati_ciz(self, ax, duvar_ust_vertices, cati_tepe_vertices):
        """Çatıyı çiz (sarkma payı dahil)"""
        # Sarkma payı hesapla (EĞİMLİ UZUNLUK)
        sarkma_payi = self.yapi.cati_sarkma_payi
        en_yari = self.yapi.en / 2
        SABIT_CATI_YUKSEKLIK = 1.3
        
        # Petek kirişin birim vektörleri
        ana_egimli_uzunluk = math.sqrt(en_yari**2 + SABIT_CATI_YUKSEKLIK**2)
        birim_yatay = en_yari / ana_egimli_uzunluk
        birim_dikey = SABIT_CATI_YUKSEKLIK / ana_egimli_uzunluk
        
        # Sarkma payının yatay ve dikey karşılıkları (EĞİMLİ mesafe)
        x_sarkma = sarkma_payi * birim_yatay
        z_sarkma = sarkma_payi * birim_dikey
        yukseklik = self.yapi.yukseklik
        
        # Genişletilmiş çatı kenar noktaları (sarkma payı dahil)
        boy = self.yapi.boy
        cati_alt_sol_on = [-x_sarkma, 0, yukseklik - z_sarkma]
        cati_alt_sag_on = [self.yapi.en + x_sarkma, 0, yukseklik - z_sarkma]
        cati_alt_sol_arka = [-x_sarkma, boy, yukseklik - z_sarkma]
        cati_alt_sag_arka = [self.yapi.en + x_sarkma, boy, yukseklik - z_sarkma]
        
        if self.yapi.cati_tipi == CatiTipi.CIFT_EGIMLI:
            # Çift eğimli çatı - ön üçgen (sarkma payı dahil)
            on_ucgen = [
                cati_alt_sol_on,
                cati_alt_sag_on,
                cati_tepe_vertices[0]
            ]
            
            # Arka üçgen (sarkma payı dahil)
            arka_ucgen = [
                cati_alt_sag_arka,
                cati_alt_sol_arka,
                cati_tepe_vertices[1]
            ]
            
            # Sol çatı yüzeyi (sarkma payı dahil)
            sol_cati = [
                cati_alt_sol_on,
                cati_alt_sol_arka,
                cati_tepe_vertices[1],
                cati_tepe_vertices[0]
            ]
            
            # Sağ çatı yüzeyi (sarkma payı dahil)
            sag_cati = [
                cati_alt_sag_on,
                cati_alt_sag_arka,
                cati_tepe_vertices[1],
                cati_tepe_vertices[0]
            ]
            
            cati_yuzeyler = [on_ucgen, arka_ucgen, sol_cati, sag_cati]
            
        else:  # Tek eğimli (sarkma payı dahil)
            # Ön üçgen
            on_cati = [
                cati_alt_sol_on,
                cati_alt_sag_on,
                cati_tepe_vertices[0]
            ]
            
            # Arka üçgen
            arka_cati = [
                cati_alt_sol_arka,
                cati_alt_sag_arka,
                cati_tepe_vertices[1]
            ]
            
            # Tek yüzey
            cati_yuzeyi = [
                cati_alt_sol_on,
                cati_alt_sol_arka,
                cati_tepe_vertices[1],
                cati_tepe_vertices[0]
            ]
            
            cati_yuzeyler = [on_cati, arka_cati, cati_yuzeyi]
        
        cati_collection = Poly3DCollection(
            cati_yuzeyler,
            alpha=0.3,
            facecolor='brown',
            edgecolor='none',
            linewidth=0
        )
        ax.add_collection3d(cati_collection)
    
    def _petek_kiris_ciz(self, ax, yukseklik, toplam_yukseklik):
        """Petek kirişleri ve NPİ desteklerini çiz (gerçek sistem)"""
        # Sabitler
        CATI_YUKSEKLIK = self.yapi.cati_yukseklik  # metre (ayarlanabilir)
        NPI_SABIT_UZUNLUK = 6.0  # metre
        NPI_YARI = NPI_SABIT_UZUNLUK / 2  # 3m
        
        # Sarkma payı al
        sarkma_payi = self.yapi.cati_sarkma_payi
        
        # Petek kirişin eğimi ve birim vektörleri
        en_yari = self.yapi.en / 2
        ana_egimli_uzunluk = math.sqrt(en_yari**2 + CATI_YUKSEKLIK**2)
        birim_yatay = en_yari / ana_egimli_uzunluk
        birim_dikey = CATI_YUKSEKLIK / ana_egimli_uzunluk
        
        # Sarkma payı EĞİMLİ UZUNLUK (petek kiriş boyunca)
        x_sarkma = sarkma_payi * birim_yatay
        z_sarkma = sarkma_payi * birim_dikey
        
        # NPİ yüksekliğini matematiksel hesapla (benzer üçgenler)
        npi_yukseklik_direk_ustunden = CATI_YUKSEKLIK * NPI_YARI / en_yari
        npi_z = yukseklik + npi_yukseklik_direk_ustunden
        
        # NPİ'nin x koordinatları (merkez ± 3m)
        merkez_x = self.yapi.en / 2
        npi_sol_x = merkez_x - NPI_YARI
        npi_sag_x = merkez_x + NPI_YARI
        
        # Her direk pozisyonunda 2 petek kiriş (sağ ve sol) + 1 NPİ (yatay)
        for y_pos in self.direk_pozisyonlari:
            # Sol petek kiriş (KIRMIZI - PETEK KİRİŞ 1)
            # Çatı tepesinden başlayıp direklerin DIŞINA doğru sarkıyor
            p_tepe = [merkez_x, y_pos, toplam_yukseklik]  # Çatı tepesi
            p1_sol_uc = [-x_sarkma, y_pos, yukseklik - z_sarkma]  # Sol uç (dışa doğru sarkan)
            ax.plot([p_tepe[0], p1_sol_uc[0]], [p_tepe[1], p1_sol_uc[1]], [p_tepe[2], p1_sol_uc[2]], 
                   'red', linewidth=3, alpha=0.9, label='Petek Kiriş 1' if y_pos == self.direk_pozisyonlari[0] else '')
            
            # Sağ petek kiriş (KIRMIZI - PETEK KİRİŞ 2)
            p2_sag_uc = [self.yapi.en + x_sarkma, y_pos, yukseklik - z_sarkma]  # Sağ uç (dışa doğru sarkan)
            ax.plot([p_tepe[0], p2_sag_uc[0]], [p_tepe[1], p2_sag_uc[1]], [p_tepe[2], p2_sag_uc[2]], 
                   'red', linewidth=3, alpha=0.9, label='Petek Kiriş 2' if y_pos == self.direk_pozisyonlari[0] else '')
            
            # NPİ yatay bağlantı (KIRMIZI - petek kirişler üzerinde, sabit 6m)
            p_npi_sol = [npi_sol_x, y_pos, npi_z]
            p_npi_sag = [npi_sag_x, y_pos, npi_z]
            ax.plot([p_npi_sol[0], p_npi_sag[0]], [p_npi_sol[1], p_npi_sag[1]], [p_npi_sol[2], p_npi_sag[2]], 
                   'red', linewidth=4, alpha=0.95, label='NPİ (6m, Yatay)' if y_pos == self.direk_pozisyonlari[0] else '')
    
    def _ara_baglanti_ciz(self, ax, yukseklik):
        """Direkler arası ara bağlantılar (siyah - h mesafesi ile)"""
        # Kaç seviye olacak
        h = self.yapi.ara_baglanti_mesafesi
        seviye_sayisi = math.ceil(yukseklik / h)
        
        # Her seviyede çizgiler çiz
        for i in range(1, seviye_sayisi + 1):
            z_seviye = min(i * h, yukseklik)  # Yüksekliği aşmamak için
            
            # Boy yönünde (sol ve sağ kenarlar)
            for y_pos1, y_pos2 in zip(self.direk_pozisyonlari[:-1], self.direk_pozisyonlari[1:]):
                # Sol kenar (x=0)
                ax.plot([0, 0], [y_pos1, y_pos2], [z_seviye, z_seviye], 
                       'k-', linewidth=2, alpha=0.7)
                # Sağ kenar (x=en)
                ax.plot([self.yapi.en, self.yapi.en], [y_pos1, y_pos2], [z_seviye, z_seviye], 
                       'k-', linewidth=2, alpha=0.7)
            
            # En yönünde - SADECE ÖN (y=0) kapalı, arka (y=boy) açık
            # Ön (y=0) - Kapalı
            ax.plot([0, self.yapi.en], [0, 0], [z_seviye, z_seviye], 
                   'k-', linewidth=2, alpha=0.7)
        
        # YEŞİL ÇİZGİLER: Ön cephe (y=0) boy yönü direk bağlantıları
        # Formda "arka_direk_sayisi" görsel olarak ÖN cephe
        on_direk = self.yapi.arka_direk_sayisi or 0
        if on_direk > 0:
            on_araligi = self.yapi.en / (on_direk + 1)
            # Direk pozisyonları
            direk_x_pozisyonlari = [0.0]
            for i in range(1, on_direk + 1):
                direk_x_pozisyonlari.append(i * on_araligi)
            direk_x_pozisyonlari.append(self.yapi.en)
            
            # Her seviyede, direklerin arasına yeşil çizgi
            for i in range(1, seviye_sayisi + 1):
                z_seviye = min(i * h, yukseklik)
                
                # Yan yana direkleri birbirine bağla (siyah - diğer profillerle aynı)
                for x1, x2 in zip(direk_x_pozisyonlari[:-1], direk_x_pozisyonlari[1:]):
                    ax.plot([x1, x2], [0, 0], [z_seviye, z_seviye], 
                           'k-', linewidth=2, alpha=0.7)
    
    def _direkler_ciz(self, ax, yukseklik):
        """Direkleri çiz"""
        # Direk pozisyonlarını kullan (zaten hesaplanmış)
        
        # Flanş uzunlukları
        alt_flans_uzunluk = 0.02  # Çok küçük (2cm)
        ust_flans_uzunluk = yukseklik * 0.01  # %1
        
        # Sol kenar direkleri (x=0)
        for y_pos in self.direk_pozisyonlari:
            # Alt flanş (sarı - çok küçük)
            ax.plot([0, 0], [y_pos, y_pos], [0, alt_flans_uzunluk], 
                   color='gold', linewidth=5, alpha=0.95)
            # Orta kısım (siyah)
            ax.plot([0, 0], [y_pos, y_pos], [alt_flans_uzunluk, yukseklik - ust_flans_uzunluk], 
                   'k-', linewidth=3, alpha=0.9)
            # Üst flanş (sarı - %1)
            ax.plot([0, 0], [y_pos, y_pos], [yukseklik - ust_flans_uzunluk, yukseklik], 
                   color='gold', linewidth=5, alpha=0.95)
        
        # Sağ kenar direkleri (x=en)
        for y_pos in self.direk_pozisyonlari:
            # Alt flanş (sarı - çok küçük)
            ax.plot([self.yapi.en, self.yapi.en], [y_pos, y_pos], [0, alt_flans_uzunluk], 
                   color='gold', linewidth=5, alpha=0.95)
            # Orta kısım (siyah)
            ax.plot([self.yapi.en, self.yapi.en], [y_pos, y_pos], [alt_flans_uzunluk, yukseklik - ust_flans_uzunluk], 
                   'k-', linewidth=3, alpha=0.9)
            # Üst flanş (sarı - %1)
            ax.plot([self.yapi.en, self.yapi.en], [y_pos, y_pos], [yukseklik - ust_flans_uzunluk, yukseklik], 
                   color='gold', linewidth=5, alpha=0.95)
    
    def _flanslar_ciz(self, ax):
        """Flanşlar artık direklerin içinde sarı renk olarak gösteriliyor"""
        # Flanşlar _direkler_ciz metodunda direğin alt ve üst kısmı olarak çiziliyor
        pass
    
    def _on_arka_direkler_ciz(self, ax, yukseklik, toplam_yukseklik):
        """Ön/arka cephedeki ara direkleri çiz (eğimli yükseklikle)"""
        SABIT_CATI_YUKSEKLIK = 1.3
        en_yari = self.yapi.en / 2
        alt_flans = 0.02
        
        # Doğru atama
        on_direk_sayisi = self.yapi.on_direk_sayisi or 0  # Ön cephe direkleri
        arka_direk_sayisi = self.yapi.arka_direk_sayisi or 0  # Arka cephe direkleri
        
        # ÖN CEPHE Direkleri (y=0) - Kullanıcıya yakın görünen taraf
        if on_direk_sayisi > 0:
            # Ön cephe için aralık hesapla
            on_araligi = self.yapi.en / (on_direk_sayisi + 1)
            
            for i in range(1, on_direk_sayisi + 1):
                x_pos = i * on_araligi
                
                # Çatı yüksekliğini hesapla
                if x_pos <= en_yari:
                    cati_ekstra = (x_pos / en_yari) * SABIT_CATI_YUKSEKLIK
                else:
                    cati_ekstra = ((self.yapi.en - x_pos) / en_yari) * SABIT_CATI_YUKSEKLIK
                
                direk_toplam_yukseklik = yukseklik + cati_ekstra
                ust_flans_uzunluk = direk_toplam_yukseklik * 0.01
                
                # Alt flanş
                ax.plot([x_pos, x_pos], [0, 0], [0, alt_flans], 
                       color='gold', linewidth=5, alpha=0.95)
                # Orta kısım
                ax.plot([x_pos, x_pos], [0, 0], [alt_flans, direk_toplam_yukseklik - ust_flans_uzunluk], 
                       'k-', linewidth=3, alpha=0.9)
                # Üst flanş
                ax.plot([x_pos, x_pos], [0, 0], [direk_toplam_yukseklik - ust_flans_uzunluk, direk_toplam_yukseklik], 
                       color='gold', linewidth=5, alpha=0.95)
        
        # ARKA CEPHE Direkleri (y=boy) - Kullanıcıdan uzak görünen taraf
        if arka_direk_sayisi > 0:
            # Arka cephe için aralık hesapla
            arka_araligi = self.yapi.en / (arka_direk_sayisi + 1)
            
            for i in range(1, arka_direk_sayisi + 1):
                x_pos = i * arka_araligi
                
                # Çatı yüksekliğini hesapla
                if x_pos <= en_yari:
                    cati_ekstra = (x_pos / en_yari) * SABIT_CATI_YUKSEKLIK
                else:
                    cati_ekstra = ((self.yapi.en - x_pos) / en_yari) * SABIT_CATI_YUKSEKLIK
                
                direk_toplam_yukseklik = yukseklik + cati_ekstra
                ust_flans_uzunluk = direk_toplam_yukseklik * 0.01
                
                # Alt flanş
                ax.plot([x_pos, x_pos], [self.yapi.boy, self.yapi.boy], [0, alt_flans], 
                       color='gold', linewidth=5, alpha=0.95)
                # Orta kısım
                ax.plot([x_pos, x_pos], [self.yapi.boy, self.yapi.boy], [alt_flans, direk_toplam_yukseklik - ust_flans_uzunluk], 
                       'k-', linewidth=3, alpha=0.9)
                # Üst flanş
                ax.plot([x_pos, x_pos], [self.yapi.boy, self.yapi.boy], [direk_toplam_yukseklik - ust_flans_uzunluk, direk_toplam_yukseklik], 
                       color='gold', linewidth=5, alpha=0.95)
    
    def _cati_ustu_profil_ciz(self, ax, yukseklik, toplam_yukseklik):
        """Çatı yatay profilleri (petek kirişin ucundan başlayıp çatı tepesine kadar)"""
        profil_araligi = self.yapi.cati_yatay_profil_araligi
        if profil_araligi is None or profil_araligi <= 0:
            return
        
        sarkma_payi = self.yapi.cati_sarkma_payi
        
        # Petek kirişin eğimli uzunluğunu hesapla (sarkma payı dahil)
        en_yari = self.yapi.en / 2
        SABIT_CATI_YUKSEKLIK = 1.3
        
        # Petek kirişin ANA eğimli uzunluğu (direklerin tepesinden çatı tepesine)
        ana_egimli_uzunluk = math.sqrt(en_yari**2 + SABIT_CATI_YUKSEKLIK**2)
        
        # Petek kirişin birim vektörleri (1m eğimli mesafenin yatay ve dikey karşılıkları)
        birim_yatay = en_yari / ana_egimli_uzunluk
        birim_dikey = SABIT_CATI_YUKSEKLIK / ana_egimli_uzunluk
        
        # TOPLAM eğimli uzunluk (sarkma payı EĞİMLİ UZUNLUK olarak eklenir)
        toplam_egimli_uzunluk = ana_egimli_uzunluk + sarkma_payi
        
        # Sarkma payının YATAY ve DİKEY karşılıkları (EĞİMLİ mesafeden)
        # Sarkma payı petek kiriş boyunca EĞİMLİ bir mesafe olduğu için:
        x_sarkma = sarkma_payi * birim_yatay
        z_sarkma = sarkma_payi * birim_dikey
        
        # Kaç profil yerleştirilecek (her taraf için)
        profil_sayisi = math.ceil(toplam_egimli_uzunluk / profil_araligi)
        
        # SOL TARAF (x: -x_sarkma -> en/2)
        for i in range(profil_sayisi + 1):
            # Petek kiriş boyunca EĞİMLİ mesafe (en uçtan başla)
            mesafe_egimli = i * profil_araligi
            
            if mesafe_egimli > toplam_egimli_uzunluk:
                break
            
            # Eğimli mesafenin yatay ve dikey karşılıklarını hesapla
            yatay_ilerleme = mesafe_egimli * birim_yatay
            dikey_ilerleme = mesafe_egimli * birim_dikey
            
            # Başlangıç noktası: sarkmanın en dış ucu
            x_pos = -x_sarkma + yatay_ilerleme
            z_pos = (yukseklik - z_sarkma) + dikey_ilerleme
            
            # Y ekseni boyunca (0'dan boy'a) profil çiz
            ax.plot([x_pos, x_pos], [0, self.yapi.boy], [z_pos, z_pos], 
                   'black', linewidth=2, alpha=0.8)
        
        # SAĞ TARAF (x: en + x_sarkma -> en/2)
        for i in range(profil_sayisi + 1):
            # Petek kiriş boyunca EĞİMLİ mesafe (en uçtan başla)
            mesafe_egimli = i * profil_araligi
            
            if mesafe_egimli > toplam_egimli_uzunluk:
                break
            
            # Eğimli mesafenin yatay ve dikey karşılıklarını hesapla
            yatay_ilerleme = mesafe_egimli * birim_yatay
            dikey_ilerleme = mesafe_egimli * birim_dikey
            
            # Başlangıç noktası: sarkmanın en dış ucu (sağdan)
            x_pos = (self.yapi.en + x_sarkma) - yatay_ilerleme
            z_pos = (yukseklik - z_sarkma) + dikey_ilerleme
            
            # Y ekseni boyunca (0'dan boy'a) profil çiz
            ax.plot([x_pos, x_pos], [0, self.yapi.boy], [z_pos, z_pos], 
                   'black', linewidth=2, alpha=0.8)
    
    def _kosebent_ciz(self, ax, yukseklik):
        """Köşebent çizimi (çapraz destek - X deseni) - SEÇİLİ ARALIKLAR"""
        # Seçili aralıkları parse et
        import json
        secili_araliklar = {}
        if self.yapi.kosebent_secili_araliklar:
            try:
                secili_araliklar = json.loads(self.yapi.kosebent_secili_araliklar)
            except:
                pass
        
        # Lente beton yüksekliğini al
        z_baslangic = 0
        if self.yapi.lente_beton_kullan and self.yapi.lente_beton_yukseklik:
            z_baslangic = self.yapi.lente_beton_yukseklik
        
        # Bir yandaki açıklık sayısı
        aciklik_sayisi = len(self.direk_pozisyonlari) - 1
        
        # Sadece seçili aralıkları kullan, default yok (JavaScript'ten gelen anahtar isimleri)
        sol_yan_secili = set(secili_araliklar.get("sol_yan", []))
        sag_yan_secili = set(secili_araliklar.get("sag_yan", []))
        
        # YAN CEPHELER
        for i in range(aciklik_sayisi):
            y1 = self.direk_pozisyonlari[i]
            y2 = self.direk_pozisyonlari[i + 1]
            
            # SOL CEPHE (x=0)
            if i in sol_yan_secili:
                # Sol alt -> sağ üst çapraz
                ax.plot([0, 0], [y1, y2], [z_baslangic, yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                # Sol üst -> sağ alt çapraz
                ax.plot([0, 0], [y1, y2], [yukseklik, z_baslangic], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
            
            # SAĞ CEPHE (x=en)
            if i in sag_yan_secili:
                # Sol alt -> sağ üst çapraz
                ax.plot([self.yapi.en, self.yapi.en], [y1, y2], [z_baslangic, yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                # Sol üst -> sağ alt çapraz
                ax.plot([self.yapi.en, self.yapi.en], [y1, y2], [yukseklik, z_baslangic], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
    
    def _on_arka_kosebent_ciz(self, ax, yukseklik):
        """Ön/Arka cephe köşebent çizimi (çapraz destek - X deseni) - SEÇİLİ ARALIKLAR"""
        # Seçili aralıkları parse et
        import json
        secili_araliklar = {}
        if self.yapi.kosebent_secili_araliklar:
            try:
                secili_araliklar = json.loads(self.yapi.kosebent_secili_araliklar)
            except:
                pass
        
        # Lente beton yüksekliğini al
        z_baslangic = 0
        if self.yapi.lente_beton_kullan and self.yapi.lente_beton_yukseklik:
            z_baslangic = self.yapi.lente_beton_yukseklik
        
        # ÖN CEPHE (y=0) - Köşe direkleri + ön ara direkler
        on_direk_sayisi = self.yapi.on_direk_sayisi or 0
        on_direk_pozisyonlari = [0.0]  # Sol köşe direği
        
        if on_direk_sayisi > 0:
            # Ara direkler var
            on_araligi = self.yapi.en / (on_direk_sayisi + 1)
            for i in range(1, on_direk_sayisi + 1):
                on_direk_pozisyonlari.append(i * on_araligi)
        
        on_direk_pozisyonlari.append(self.yapi.en)  # Sağ köşe direği
        
        on_aciklik_sayisi = len(on_direk_pozisyonlari) - 1
        on_cephe_secili = set(secili_araliklar.get("on_cephe", []))
        
        for i in range(on_aciklik_sayisi):
            if i in on_cephe_secili:
                x1 = on_direk_pozisyonlari[i]
                x2 = on_direk_pozisyonlari[i + 1]
                
                # ÖN CEPHE (y=0) - X deseni
                ax.plot([x1, x2], [0, 0], [z_baslangic, yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                ax.plot([x1, x2], [0, 0], [yukseklik, z_baslangic], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
        
        # ARKA CEPHE (y=boy) - Köşe direkleri + arka ara direkler
        arka_direk_sayisi = self.yapi.arka_direk_sayisi or 0
        arka_direk_pozisyonlari = [0.0]  # Sol köşe direği
        
        if arka_direk_sayisi > 0:
            # Ara direkler var
            arka_araligi = self.yapi.en / (arka_direk_sayisi + 1)
            for i in range(1, arka_direk_sayisi + 1):
                arka_direk_pozisyonlari.append(i * arka_araligi)
        
        arka_direk_pozisyonlari.append(self.yapi.en)  # Sağ köşe direği
        
        arka_aciklik_sayisi = len(arka_direk_pozisyonlari) - 1
        arka_cephe_secili = set(secili_araliklar.get("arka_cephe", []))
        
        for i in range(arka_aciklik_sayisi):
            if i in arka_cephe_secili:
                x1 = arka_direk_pozisyonlari[i]
                x2 = arka_direk_pozisyonlari[i + 1]
                
                # ARKA CEPHE (y=boy) - X deseni
                ax.plot([x1, x2], [self.yapi.boy, self.yapi.boy], [z_baslangic, yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                ax.plot([x1, x2], [self.yapi.boy, self.yapi.boy], [yukseklik, z_baslangic], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
    
    def _lente_beton_ciz(self, ax):
        """Lente beton çizimi - SEÇİLİ ARALIKLAR"""
        if not self.yapi.lente_beton_kullan:
            return
        
        import json
        secili_araliklar = {}
        if self.yapi.lente_beton_secili_araliklar:
            try:
                secili_araliklar = json.loads(self.yapi.lente_beton_secili_araliklar)
            except:
                pass
        
        if not secili_araliklar:
            return
        
        lente_yukseklik = self.yapi.lente_beton_yukseklik
        
        # SAĞ YAN - Dış duvar
        sag_yan_secili = set(secili_araliklar.get("sag_yan", []))
        for i in range(len(self.direk_pozisyonlari) - 1):
            if i in sag_yan_secili:
                y1 = self.direk_pozisyonlari[i]
                y2 = self.direk_pozisyonlari[i + 1]
                
                vertices = [
                    [self.yapi.en, y1, 0],
                    [self.yapi.en, y2, 0],
                    [self.yapi.en, y2, lente_yukseklik],
                    [self.yapi.en, y1, lente_yukseklik]
                ]
                from mpl_toolkits.mplot3d.art3d import Poly3DCollection
                poly = Poly3DCollection([vertices], alpha=0.4, facecolor='gray', edgecolor='darkgray')
                ax.add_collection3d(poly)
        
        # SOL YAN - Dış duvar
        sol_yan_secili = set(secili_araliklar.get("sol_yan", []))
        for i in range(len(self.direk_pozisyonlari) - 1):
            if i in sol_yan_secili:
                y1 = self.direk_pozisyonlari[i]
                y2 = self.direk_pozisyonlari[i + 1]
                
                vertices = [
                    [0, y1, 0],
                    [0, y2, 0],
                    [0, y2, lente_yukseklik],
                    [0, y1, lente_yukseklik]
                ]
                from mpl_toolkits.mplot3d.art3d import Poly3DCollection
                poly = Poly3DCollection([vertices], alpha=0.4, facecolor='gray', edgecolor='darkgray')
                ax.add_collection3d(poly)
        
        # ÖN CEPHE - Dış duvar
        on_cephe_secili = set(secili_araliklar.get("on_cephe", []))
        on_direk_sayisi = self.yapi.on_direk_sayisi or 0
        on_direk_pozisyonlari = [0.0]
        if on_direk_sayisi > 0:
            on_araligi = self.yapi.en / (on_direk_sayisi + 1)
            for j in range(1, on_direk_sayisi + 1):
                on_direk_pozisyonlari.append(j * on_araligi)
        on_direk_pozisyonlari.append(self.yapi.en)
        
        for i in range(len(on_direk_pozisyonlari) - 1):
            if i in on_cephe_secili:
                x1 = on_direk_pozisyonlari[i]
                x2 = on_direk_pozisyonlari[i + 1]
                
                vertices = [
                    [x1, 0, 0],
                    [x2, 0, 0],
                    [x2, 0, lente_yukseklik],
                    [x1, 0, lente_yukseklik]
                ]
                from mpl_toolkits.mplot3d.art3d import Poly3DCollection
                poly = Poly3DCollection([vertices], alpha=0.4, facecolor='gray', edgecolor='darkgray')
                ax.add_collection3d(poly)
        
        # ARKA CEPHE - Dış duvar
        arka_cephe_secili = set(secili_araliklar.get("arka_cephe", []))
        arka_direk_sayisi = self.yapi.arka_direk_sayisi or 0
        arka_direk_pozisyonlari = [0.0]
        if arka_direk_sayisi > 0:
            arka_araligi = self.yapi.en / (arka_direk_sayisi + 1)
            for j in range(1, arka_direk_sayisi + 1):
                arka_direk_pozisyonlari.append(j * arka_araligi)
        arka_direk_pozisyonlari.append(self.yapi.en)
        
        for i in range(len(arka_direk_pozisyonlari) - 1):
            if i in arka_cephe_secili:
                x1 = arka_direk_pozisyonlari[i]
                x2 = arka_direk_pozisyonlari[i + 1]
                
                vertices = [
                    [x1, self.yapi.boy, 0],
                    [x2, self.yapi.boy, 0],
                    [x2, self.yapi.boy, lente_yukseklik],
                    [x1, self.yapi.boy, lente_yukseklik]
                ]
                from mpl_toolkits.mplot3d.art3d import Poly3DCollection
                poly = Poly3DCollection([vertices], alpha=0.4, facecolor='gray', edgecolor='darkgray')
                ax.add_collection3d(poly)
    
    def _cati_kosebent_ciz(self, ax, yukseklik, toplam_yukseklik):
        """Çatı makası köşebent çizimi (çapraz destek - X deseni) - SEÇİLİ ARALIKLAR"""
        # Seçili aralıkları parse et
        import json
        secili_araliklar = {}
        if self.yapi.kosebent_secili_araliklar:
            try:
                secili_araliklar = json.loads(self.yapi.kosebent_secili_araliklar)
            except:
                pass
        
        cati_makasi_secili = set(secili_araliklar.get("cati_makasi", []))
        if not cati_makasi_secili:
            return
        
        # Her aralık için köşebent çiz
        aciklik_sayisi = len(self.direk_pozisyonlari) - 1
        
        for i in range(aciklik_sayisi):
            if i in cati_makasi_secili:
                y1 = self.direk_pozisyonlari[i]
                y2 = self.direk_pozisyonlari[i + 1]
                
                # Petek kirişlerin uç noktaları (çatı tepesinde)
                tepe_x = self.yapi.en / 2
                
                # SOL TARAF - X deseni
                # Çapraz 1: Sol dikey duvar (x=0, y=y1, z=yukseklik) -> Çatı tepesi (x=en/2, y=y2, z=toplam_yukseklik)
                ax.plot([0, tepe_x], [y1, y2], [yukseklik, toplam_yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                # Çapraz 2: Sol dikey duvar (x=0, y=y2, z=yukseklik) -> Çatı tepesi (x=en/2, y=y1, z=toplam_yukseklik)
                ax.plot([0, tepe_x], [y2, y1], [yukseklik, toplam_yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                
                # SAĞ TARAF - X deseni
                # Çapraz 3: Sağ dikey duvar (x=en, y=y1, z=yukseklik) -> Çatı tepesi (x=en/2, y=y2, z=toplam_yukseklik)
                ax.plot([self.yapi.en, tepe_x], [y1, y2], [yukseklik, toplam_yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
                # Çapraz 4: Sağ dikey duvar (x=en, y=y2, z=yukseklik) -> Çatı tepesi (x=en/2, y=y1, z=toplam_yukseklik)
                ax.plot([self.yapi.en, tepe_x], [y2, y1], [yukseklik, toplam_yukseklik], 
                       'black', linewidth=2.5, alpha=0.8, linestyle='-')
    
    def _boy_yonu_baglanti_ciz(self, ax, yukseklik):
        """Boy yönünde yan yana direkleri birbirine bağlayan profiller (dış cephede siyah)"""
        # DIŞ CEPHEDE yan yana direklerin arasında bağlantı
        # Yüksekliğin ortasında
        orta_yukseklik = yukseklik * 0.6
        
        for i in range(len(self.direk_pozisyonlari) - 1):
            y_pos1 = self.direk_pozisyonlari[i]
            y_pos2 = self.direk_pozisyonlari[i + 1]
            
            # Sol kenar dış cephe (x=0) - yan yana direkleri bağla
            ax.plot([0, 0], [y_pos1, y_pos2], [orta_yukseklik, orta_yukseklik], 
                   'k-', linewidth=2.5, alpha=0.8)
            
            # Sağ kenar dış cephe (x=en) - yan yana direkleri bağla
            ax.plot([self.yapi.en, self.yapi.en], [y_pos1, y_pos2], [orta_yukseklik, orta_yukseklik], 
                   'k-', linewidth=2.5, alpha=0.8)
    
    def plan_cizim_olustur(self) -> str:
        """
        2D plan görünümü oluşturur (üstten bakış)
        
        Returns:
            Base64 encoded PNG görsel
        """
        fig, ax = plt.subplots(figsize=(10, 8))
        
        en = self.yapi.en
        boy = self.yapi.boy
        
        # Dış çerçeve
        cerceve = plt.Rectangle((0, 0), en, boy, 
                                fill=False, edgecolor='navy', linewidth=3)
        ax.add_patch(cerceve)
        
        # Direkleri çiz (siyah daireler ve sarı flanş tabanı) - pozisyonlar zaten hesaplanmış
        for y_pos in self.direk_pozisyonlari:
            # Sarı flanş (küçük daire - direğin tabanı)
            ax.plot(0, y_pos, 'o', markersize=8, markerfacecolor='gold', 
                   markeredgecolor='orange', markeredgewidth=1.5, alpha=0.9)
            ax.plot(en, y_pos, 'o', markersize=8, markerfacecolor='gold',
                   markeredgecolor='orange', markeredgewidth=1.5, alpha=0.9)
            
            # Siyah direk (üstte)
            ax.plot(0, y_pos, 'ko', markersize=6, markerfacecolor='black')
            ax.plot(en, y_pos, 'ko', markersize=6, markerfacecolor='black')
        
        # Ön/arka ara direkleri çiz (plan görünümü)
        # TERS: Görsel perspektife göre değiştirdik
        on_direk = self.yapi.arka_direk_sayisi or 0  # Formda "arka" ama görsel ön
        arka_direk = self.yapi.on_direk_sayisi or 0  # Formda "ön" ama görsel arka
        
        # ÖN CEPHE direkleri (y=0) - Alt taraf
        if on_direk > 0:
            on_araligi = en / (on_direk + 1)
            for i in range(1, on_direk + 1):
                x_pos = i * on_araligi
                ax.plot(x_pos, 0, 'o', markersize=8, markerfacecolor='gold',
                       markeredgecolor='orange', markeredgewidth=1.5, alpha=0.9)
                ax.plot(x_pos, 0, 'ko', markersize=6, markerfacecolor='black')
        
        # ARKA CEPHE direkleri (y=boy) - Üst taraf
        if arka_direk > 0:
            arka_araligi = en / (arka_direk + 1)
            for i in range(1, arka_direk + 1):
                x_pos = i * arka_araligi
                ax.plot(x_pos, boy, 'o', markersize=8, markerfacecolor='gold',
                       markeredgecolor='orange', markeredgewidth=1.5, alpha=0.9)
                ax.plot(x_pos, boy, 'ko', markersize=6, markerfacecolor='black')
        
        # Cephe etiketleri ekle (yerler değiştirildi)
        ax.text(en/2, -0.5, 'ARKA CEPHE', 
               ha='center', fontsize=11, fontweight='normal', color='darkblue')
        ax.text(en/2, boy+0.5, 'ÖN CEPHE', 
               ha='center', fontsize=11, fontweight='normal', color='darkblue')
        
        # Boy yönü bağlantı direkleri (siyah çizgiler - yan yana direkleri bağlayan)
        for i in range(len(self.direk_pozisyonlari) - 1):
            y_pos1 = self.direk_pozisyonlari[i]
            y_pos2 = self.direk_pozisyonlari[i + 1]
            
            # Sol kenar bağlantısı (x=0'da dikey)
            ax.plot([0, 0], [y_pos1, y_pos2], 'k-', linewidth=2, alpha=0.7)
            
            # Sağ kenar bağlantısı (x=en'de dikey)
            ax.plot([en, en], [y_pos1, y_pos2], 'k-', linewidth=2, alpha=0.7)
        
        # Çatı makaslarını göster (kırmızı çizgiler - her direkte)
        for y_pos in self.direk_pozisyonlari:
            # Karşılıklı direkleri bağlayan kırmızı çizgi
            ax.plot([0, en], [y_pos, y_pos], 'r--', linewidth=1.5, alpha=0.5)
        
        # Direk aralıklarını göster (max 2 basamak)
        for i in range(len(self.direk_pozisyonlari) - 1):
            y_mid = (self.direk_pozisyonlari[i] + self.direk_pozisyonlari[i+1]) / 2
            ax.annotate(f'{self.yapi.direk_araligi:.2f}m', 
                       xy=(en/2, y_mid), 
                       ha='center', fontsize=9, color='blue')
        
        # Boyutları göster
        ax.annotate('', xy=(en+1, 0), xytext=(en+1, boy),
                   arrowprops=dict(arrowstyle='<->', color='red', lw=2))
        ax.text(en+1.5, boy/2, f'Boy: {boy}m', 
               rotation=90, va='center', fontsize=11, color='red', fontweight='bold')
        
        ax.annotate('', xy=(0, -1.2), xytext=(en, -1.2),
                   arrowprops=dict(arrowstyle='<->', color='red', lw=2))
        ax.text(en/2, -2, f'En: {en:.2f}m', 
               ha='center', fontsize=11, color='red', fontweight='bold')
        
        # Ayarlar
        ax.set_xlim([-2, en+3])
        ax.set_ylim([-3, boy+2])
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.set_xlabel('En (m)', fontsize=10)
        ax.set_ylabel('Boy (m)', fontsize=10)
        
        plt.title(
            f"{self.yapi.yapi_tipi.value.title()} - Plan Görünümü\n"
            f"Direk Sayısı: {len(self.direk_pozisyonlari) * 2}",
            fontsize=14,
            fontweight='bold'
        )
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig) -> str:
        """Matplotlib figure'ı base64 string'e çevirir"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return img_base64


def tasarim_olustur(girdi: TasarimGirdisi) -> dict:
    """
    Yapı tasarımı oluşturur
    
    Args:
        girdi: Kullanıcıdan alınan tasarım girdisi
        
    Returns:
        İzometrik ve plan görünümleri içeren dict
    """
    tasarimci = YapiTasarimci(girdi)
    
    return {
        "izometrik_gorunum": tasarimci.izometrik_cizim_olustur(),
        "plan_gorunum": tasarimci.plan_cizim_olustur(),
        "format": "base64_png"
    }