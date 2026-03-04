"""
Pydantic modelleri - Veri doğrulama ve serileştirme
"""
from pydantic import BaseModel, Field
from typing import Literal, Optional
from enum import Enum


class YapiTipi(str, Enum):
    """Yapı tipleri"""
    SAMANLIK = "samanlık"
    DEPO = "depo"
    AHIR = "ahır"


class CatiTipi(str, Enum):
    """Çatı tipleri"""
    TEK_EGIMLI = "tek eğimli"
    CIFT_EGIMLI = "çift eğimli makas"


class DepoTipi(str, Enum):
    """Depo tipi - kapalı veya açık"""
    KAPALI = "kapalı"
    ACIK = "açık"


class CatiKaplamaTipi(str, Enum):
    """Çatı kaplama tipi"""
    SANDWICH_PANEL = "sandwich panel"
    SAC_KAPLAMA = "saç kaplama"


class YapiBilgileri(BaseModel):
    """Yapı boyutları ve özellikleri"""
    yapi_tipi: YapiTipi = Field(..., description="Yapı tipi")
    en: float = Field(..., gt=0, description="Yapı eni (metre)")
    boy: float = Field(..., gt=0, description="Yapı boyu (metre)")
    yukseklik: float = Field(..., gt=0, description="Yapı yüksekliği (metre)")
    direk_sayisi: Optional[int] = Field(None, gt=1, description="Bir yandaki direk sayısı (opsiyonel)")
    direk_araligi: Optional[float] = Field(None, gt=0, description="Direk aralığı (metre) - direk sayısı verilirse otomatik hesaplanır")
    on_direk_sayisi: Optional[int] = Field(None, ge=0, description="Ön cephe ara direk sayısı")
    arka_direk_sayisi: Optional[int] = Field(None, ge=0, description="Arka cephe ara direk sayısı")
    on_arka_direk_araligi: Optional[float] = Field(None, gt=0, description="Ön/arka direk aralığı (metre)")
    cati_tipi: CatiTipi = Field(..., description="Çatı tipi")
    cati_egim_acisi: Optional[float] = Field(15.0, ge=0, le=45, description="Çatı eğim açısı (derece)")
    cati_sarkma_payi: Optional[float] = Field(0.5, ge=0, description="Çatı sarkma payı (metre)")
    cati_yukseklik: Optional[float] = Field(1.3, gt=0, description="Çatı yüksekliği - direk bitişinden tepeye (metre)")
    cati_yatay_profil_araligi: Optional[float] = Field(1.0, gt=0, description="Çatı yatay profil aralığı (metre)")
    depo_tipi: DepoTipi = Field(default=DepoTipi.KAPALI, description="Depo tipi (kapalı/açık)")
    ara_baglanti_mesafesi: Optional[float] = Field(default=2.0, gt=0, description="Direkler arası ara bağlantı mesafesi - h (metre)")
    kosebent_kullan: Optional[bool] = Field(default=True, description="Köşebent kullanılsın mı")
    kosebent_secili_araliklar: Optional[str] = Field(default=None, description="Seçili köşebent aralıkları (JSON)")
    lente_beton_kullan: Optional[bool] = Field(default=False, description="Lente beton kullanılsın mı")
    lente_beton_yukseklik: Optional[float] = Field(default=0.5, gt=0, description="Lente beton yüksekliği (metre)")
    lente_beton_secili_araliklar: Optional[str] = Field(default=None, description="Seçili lente beton aralıkları (JSON)")
    
    def __init__(self, **data):
        super().__init__(**data)
        # Eğer direk_sayisi verilmişse, direk_araligi'ni otomatik hesapla
        if self.direk_sayisi is not None and self.direk_araligi is None:
            self.direk_araligi = self.boy / (self.direk_sayisi - 1)
        # Eğer ikisi de verilmemişse hata
        if self.direk_sayisi is None and self.direk_araligi is None:
            raise ValueError("direk_sayisi veya direk_araligi belirtilmelidir")


class MetalProfil(BaseModel):
    """Metal profil bilgileri"""
    dikey_direk_profili: str = Field(..., description="Dikey direk profili (ör: 40x40 mm)")
    direk_birim_fiyat: float = Field(..., gt=0, description="Direk birim fiyatı (₺/metre)")
    
    yatay_baglanti_profili: str = Field(..., description="Yatay bağlantı profili (ör: 30x40 mm)")
    yatay_birim_fiyat: float = Field(..., gt=0, description="Yatay profil birim fiyatı (₺/metre)")
    
    ara_baglanti_profili: str = Field(default="30x30 mm", description="Ara bağlantı profili (yeşil)")
    ara_baglanti_birim_fiyat: Optional[float] = Field(None, gt=0, description="Ara bağlantı birim fiyatı (₺/metre)")
    
    petek_kiris_profili: str = Field(..., description="Petek kiriş profili (ör: 140'lık açma petek)")
    petek_kiris_kg_6m: float = Field(..., gt=0, description="Petek kiriş ağırlığı (kg/6m)")
    petek_kiris_birim_fiyat: float = Field(..., gt=0, description="Petek kiriş birim fiyatı (₺/kg)")
    
    npi_profili: str = Field(..., description="NPİ profili - destek demiri (ör: 100'lük)")
    npi_kg_6m: float = Field(..., gt=0, description="NPİ ağırlığı (kg/6m)")
    npi_birim_fiyat: float = Field(..., gt=0, description="NPİ birim fiyatı (₺/kg)")
    
    flans_alt_boyutu: str = Field(default="20x20 cm", description="Alt flanş boyutu - zemin (ör: 20x20 cm)")
    flans_alt_birim_fiyat: float = Field(default=50, gt=0, description="Alt flanş birim fiyatı (₺/adet)")
    
    flans_ust_boyutu: str = Field(default="15x15 cm", description="Üst flanş boyutu - direk üstü (ör: 15x15 cm)")
    flans_ust_birim_fiyat: float = Field(default=40, gt=0, description="Üst flanş birim fiyatı (₺/adet)")
    
    kosebent_profili: str = Field(default="50x50 mm", description="Köşebent profili - çapraz destek (ör: 50x50 mm)")
    kosebent_kg_6m: float = Field(default=23, gt=0, description="Köşebent ağırlığı (kg/6m)")
    kosebent_birim_fiyat: float = Field(default=85, gt=0, description="Köşebent birim fiyatı (₺/kg)")


class KaplamaBilgileri(BaseModel):
    """Kaplama bilgileri"""
    cati_kaplama_tipi: CatiKaplamaTipi = Field(..., description="Çatı kaplama tipi")
    panel_birim_fiyat: float = Field(..., gt=0, description="Panel/Saç birim fiyatı (₺/m²)")
    panel_kalinlik: int = Field(50, gt=0, description="Panel/Saç kalınlığı (mm)")
    mahya_birim_fiyat: float = Field(..., gt=0, description="Mahya birim fiyatı (₺/adet)")


class DigerMalzemeler(BaseModel):
    """Diğer malzemeler (vidalar, boya, vb.)"""
    vida_birim_fiyat: float = Field(..., gt=0, description="Vida birim fiyatı (₺/adet)")
    semer_panel_kullan: Optional[bool] = Field(default=False, description="Semer panel kullanılsın mı")
    semer_panel_birim_fiyat: Optional[float] = Field(default=5, gt=0, description="Semer panel birim fiyatı (₺/adet)")
    antipas_birim_fiyat: float = Field(..., gt=0, description="Antipas birim fiyatı (₺/teneke)")
    tiner_birim_fiyat: float = Field(..., gt=0, description="Tiner birim fiyatı (₺/teneke)")
    boya_birim_fiyat: float = Field(..., gt=0, description="Boya birim fiyatı (₺/teneke)")
    elektrot_birim_fiyat: float = Field(..., gt=0, description="Elektrot birim fiyatı (₺/paket)")
    sapli_rulo_birim_fiyat: float = Field(..., gt=0, description="Saplı rulo birim fiyatı (₺/adet)")
    parmak_rulo_birim_fiyat: float = Field(..., gt=0, description="Parmak rulo birim fiyatı (₺/adet)")
    spiral_tas_birim_fiyat: float = Field(..., gt=0, description="Spiral taş birim fiyatı (₺/kutu)")


class TasarimGirdisi(BaseModel):
    """API'ye gönderilecek tam girdi"""
    yapi: YapiBilgileri
    metal: MetalProfil
    kaplama: KaplamaBilgileri
    diger: DigerMalzemeler
    iscilik_yuzdesi: float = Field(default=50, ge=0, le=100, description="İşçilik yüzdesi")


class MalzemeKalemi(BaseModel):
    """Tek bir malzeme kalemi"""
    name: str = Field(..., description="Malzeme adı")
    quantity: int = Field(..., description="Adet/Sayı")
    total_length_m: Optional[float] = Field(None, description="Toplam uzunluk (metre)")
    total_area_m2: Optional[float] = Field(None, description="Toplam alan (m²)")
    unit_price: float = Field(..., description="Birim fiyat (₺)")
    total_price: float = Field(..., description="Toplam fiyat (₺)")


class YapiOzeti(BaseModel):
    """Yapı özet bilgisi"""
    type: str = Field(..., description="Yapı tipi")
    dimensions: str = Field(..., description="Boyutlar (EnxBoyxYükseklik)")


class HesaplamaYanit(BaseModel):
    """API yanıt modeli"""
    structure_summary: YapiOzeti
    materials: list[MalzemeKalemi]
    malzeme_toplam: float = Field(..., description="Malzeme toplamı - KDV hariç (₺)")
    kdv_tutar: float = Field(..., description="KDV tutarı (%20) (₺)")
    kdv_dahil_toplam: float = Field(..., description="KDV dahil toplam (₺)")
    iscilik_yuzdesi: float = Field(..., description="İşçilik yüzdesi (%)")
    iscilik_tutar: float = Field(..., description="İşçilik tutarı (₺)")
    total_cost: float = Field(..., description="Genel toplam maliyet (₺)")
    notes: Optional[list[str]] = Field(default_factory=list, description="Notlar ve açıklamalar")

