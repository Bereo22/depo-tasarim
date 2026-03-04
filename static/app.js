// API Base URL
const API_BASE = window.location.origin;

// Form submit handler
document.getElementById('calculationForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // Buton durumunu değiştir
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    btnText.style.display = 'none';
    btnLoader.style.display = 'block';
    submitBtn.disabled = true;
    
    // Form verilerini topla
    const formData = {
        yapi: {
            yapi_tipi: document.getElementById('yapi_tipi').value,
            en: parseFloat(document.getElementById('en').value),
            boy: parseFloat(document.getElementById('boy').value),
            yukseklik: parseFloat(document.getElementById('yukseklik').value),
            direk_sayisi: document.getElementById('direk_sayisi').value ? parseInt(document.getElementById('direk_sayisi').value) : null,
            direk_araligi: document.getElementById('direk_araligi').value ? parseFloat(document.getElementById('direk_araligi').value) : null,
            on_direk_sayisi: document.getElementById('on_direk_sayisi').value ? parseInt(document.getElementById('on_direk_sayisi').value) : null,
            arka_direk_sayisi: document.getElementById('arka_direk_sayisi').value ? parseInt(document.getElementById('arka_direk_sayisi').value) : null,
            on_arka_direk_araligi: document.getElementById('on_arka_direk_araligi').value ? parseFloat(document.getElementById('on_arka_direk_araligi').value) : null,
            cati_tipi: document.getElementById('cati_tipi').value,
            cati_egim_acisi: parseFloat(document.getElementById('cati_egim_acisi').value),
            cati_sarkma_payi: document.getElementById('cati_sarkma_payi').value !== '' ? parseFloat(document.getElementById('cati_sarkma_payi').value) : 0.5,
            cati_yatay_profil_araligi: document.getElementById('cati_yatay_profil_araligi').value !== '' ? parseFloat(document.getElementById('cati_yatay_profil_araligi').value) : 1.0,
            cati_yukseklik: document.getElementById('cati_yukseklik').value !== '' ? parseFloat(document.getElementById('cati_yukseklik').value) : 1.3,
            depo_tipi: document.getElementById('depo_tipi').value,
            ara_baglanti_mesafesi: parseFloat(document.getElementById('ara_baglanti_mesafesi').value) || 2.0,
            kosebent_kullan: document.getElementById('kosebent_kullan').checked,
            kosebent_secili_araliklar: document.getElementById('kosebent_secili_araliklar').value || '{}',
            lente_beton_kullan: document.getElementById('lente_beton_kullan').checked,
            lente_beton_yukseklik: document.getElementById('lente_beton_yukseklik').value !== '' ? parseFloat(document.getElementById('lente_beton_yukseklik').value) : 0.5,
            lente_beton_secili_araliklar: document.getElementById('lente_beton_secili_araliklar').value || '{}'
        },
        metal: {
            dikey_direk_profili: document.getElementById('dikey_direk_profili').value,
            direk_birim_fiyat: parseFloat(document.getElementById('direk_birim_fiyat').value),
            yatay_baglanti_profili: document.getElementById('yatay_baglanti_profili').value,
            yatay_birim_fiyat: parseFloat(document.getElementById('yatay_birim_fiyat').value),
            ara_baglanti_birim_fiyat: document.getElementById('ara_baglanti_birim_fiyat').value ? parseFloat(document.getElementById('ara_baglanti_birim_fiyat').value) : null,
            petek_kiris_profili: document.getElementById('petek_kiris_profili').value,
            petek_kiris_kg_6m: parseFloat(document.getElementById('petek_kiris_kg_6m').value),
            petek_kiris_birim_fiyat: parseFloat(document.getElementById('petek_kiris_birim_fiyat').value),
            npi_profili: document.getElementById('npi_profili').value,
            npi_kg_6m: parseFloat(document.getElementById('npi_kg_6m').value),
            npi_birim_fiyat: parseFloat(document.getElementById('npi_birim_fiyat').value),
            flans_alt_boyutu: document.getElementById('flans_alt_boyutu').value,
            flans_alt_birim_fiyat: parseFloat(document.getElementById('flans_alt_birim_fiyat').value),
            flans_ust_boyutu: document.getElementById('flans_ust_boyutu').value,
            flans_ust_birim_fiyat: parseFloat(document.getElementById('flans_ust_birim_fiyat').value),
            kosebent_profili: document.getElementById('kosebent_profili').value,
            kosebent_kg_6m: parseFloat(document.getElementById('kosebent_kg_6m').value),
            kosebent_birim_fiyat: parseFloat(document.getElementById('kosebent_birim_fiyat').value)
        },
        kaplama: {
            cati_kaplama_tipi: document.getElementById('cati_kaplama_tipi').value,
            panel_birim_fiyat: parseFloat(document.getElementById('panel_birim_fiyat').value),
            panel_kalinlik: parseInt(document.getElementById('panel_kalinlik').value),
            mahya_birim_fiyat: parseFloat(document.getElementById('mahya_birim_fiyat').value)
        },
        diger: {
            vida_birim_fiyat: parseFloat(document.getElementById('vida_birim_fiyat').value),
            antipas_birim_fiyat: parseFloat(document.getElementById('antipas_birim_fiyat').value),
            tiner_birim_fiyat: parseFloat(document.getElementById('tiner_birim_fiyat').value),
            boya_birim_fiyat: parseFloat(document.getElementById('boya_birim_fiyat').value),
            elektrot_birim_fiyat: parseFloat(document.getElementById('elektrot_birim_fiyat').value),
            sapli_rulo_birim_fiyat: parseFloat(document.getElementById('sapli_rulo_birim_fiyat').value),
            parmak_rulo_birim_fiyat: parseFloat(document.getElementById('parmak_rulo_birim_fiyat').value),
            spiral_tas_birim_fiyat: parseFloat(document.getElementById('spiral_tas_birim_fiyat').value)
        },
        iscilik_yuzdesi: parseFloat(document.getElementById('iscilik_yuzdesi').value)
    };
    
    try {
        // Tam rapor al (hem hesaplama hem tasarım)
        const response = await fetch(`${API_BASE}/full-report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            console.error('Server error:', errorData);
            let errorMsg = 'API isteği başarısız oldu';
            if (errorData.error) {
                errorMsg = errorData.error;
            }
            if (errorData.details && Array.isArray(errorData.details)) {
                errorMsg += '\n\nDetaylar:\n' + errorData.details.join('\n');
            }
            throw new Error(errorMsg);
        }
        
        const data = await response.json();
        
        // Görselleri göster
        displayDesigns(data.tasarim);
        
        // Maliyeti göster
        displayCosts(data.hesaplama);
        
        // Maliyet bölümüne kaydır
        document.getElementById('costContainer').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'nearest' 
        });
        
    } catch (error) {
        alert('Hata oluştu: ' + error.message);
        console.error('Error:', error);
    } finally {
        // Buton durumunu geri al
        btnText.style.display = 'block';
        btnLoader.style.display = 'none';
        submitBtn.disabled = false;
    }
});

// Tasarım görsellerini göster
function displayDesigns(tasarim) {
    const container = document.getElementById('designContainer');
    
    container.innerHTML = `
        <div class="design-images">
            <div class="design-card">
                <h3>İzometrik Görünüm (3D)</h3>
                <img id="izometrikImg" src="data:image/png;base64,${tasarim.izometrik_gorunum}" alt="İzometrik Görünüm">
                <button class="btn-download" onclick="downloadImage('izometrikImg', 'izometrik-gorunum.png')">
                    📥 İndir (PNG)
                </button>
            </div>
            <div class="design-card">
                <h3>Plan Görünümü (Üstten Bakış)</h3>
                <img id="planImg" src="data:image/png;base64,${tasarim.plan_gorunum}" alt="Plan Görünümü">
                <button class="btn-download" onclick="downloadImage('planImg', 'plan-gorunum.png')">
                    📥 İndir (PNG)
                </button>
            </div>
        </div>
    `;
}

// Maliyet bilgilerini göster
function displayCosts(hesaplama) {
    const container = document.getElementById('costContainer');
    const content = document.getElementById('costContent');
    
    // Yapı özeti
    const summary = hesaplama.structure_summary;
    
    // Malzemeler tablosu
    let materialsHtml = `
        <div class="structure-summary">
            <div class="info">
                <strong>${summary.type}</strong><br>
                ${summary.dimensions}
            </div>
            <div class="info">
                <strong>${formatCurrency(hesaplama.total_cost)}</strong><br>
                Toplam Maliyet
            </div>
        </div>
        
        <table class="materials-table">
            <thead>
                <tr>
                    <th>Malzeme</th>
                    <th>Adet</th>
                    <th>Uzunluk/Alan</th>
                    <th>Birim Fiyat</th>
                    <th>Toplam Fiyat</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    hesaplama.materials.forEach(material => {
        let quantityInfo = '';
        if (material.total_length_m) {
            quantityInfo = `${material.total_length_m} m`;
        } else if (material.total_area_m2) {
            quantityInfo = `${material.total_area_m2} m²`;
        }
        
        materialsHtml += `
            <tr>
                <td><strong>${material.name}</strong></td>
                <td>${material.quantity}</td>
                <td>${quantityInfo}</td>
                <td>${formatCurrency(material.unit_price)}</td>
                <td class="price">${formatCurrency(material.total_price)}</td>
            </tr>
        `;
    });
    
    materialsHtml += `
            </tbody>
        </table>
    `;
    
    // Notlar varsa ekle
    if (hesaplama.notes && hesaplama.notes.length > 0) {
        materialsHtml += `
            <div class="notes">
                <h4>Notlar ve Açıklamalar</h4>
                <ul>
        `;
        hesaplama.notes.forEach(note => {
            materialsHtml += `<li>${note}</li>`;
        });
        materialsHtml += `
                </ul>
            </div>
        `;
    }
    
    // Maliyet özeti
    materialsHtml += `
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 12px; margin-top: 20px; color: white;">
            <h3 style="margin: 0 0 15px 0; color: white;">MALİYET ÖZETİ</h3>
            <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span><strong>Malzeme Toplamı (KDV Hariç):</strong></span>
                    <span style="font-size: 18px;"><strong>${formatCurrency(hesaplama.malzeme_toplam)}</strong></span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span>KDV (%20):</span>
                    <span style="font-size: 16px;">${formatCurrency(hesaplama.kdv_tutar)}</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.3);">
                    <span><strong>Malzeme (KDV Dahil):</strong></span>
                    <span style="font-size: 18px;"><strong>${formatCurrency(hesaplama.kdv_dahil_toplam)}</strong></span>
                </div>
            </div>
            <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                <div style="display: flex; justify-content: space-between;">
                    <span>İşçilik (%${hesaplama.iscilik_yuzdesi}):</span>
                    <span style="font-size: 18px;"><strong>${formatCurrency(hesaplama.iscilik_tutar)}</strong></span>
                </div>
            </div>
            <div style="background: rgba(255,255,255,0.95); padding: 20px; border-radius: 8px; color: #333; text-align: center;">
                <div style="font-size: 14px; color: #666; margin-bottom: 5px;">GENEL TOPLAM</div>
                <div style="font-size: 32px; font-weight: bold; color: #667eea;">${formatCurrency(hesaplama.total_cost)}</div>
            </div>
        </div>
        <div style="text-align: center; margin-top: 20px;">
            <button class="btn-download" onclick="downloadCostList()" style="font-size: 16px; padding: 12px 30px;">
                📥 Maliyet Analizi İndir (PNG)
            </button>
        </div>
    `;
    
    content.innerHTML = materialsHtml;
    container.style.display = 'block';
}

// Para formatı
function formatCurrency(amount) {
    return new Intl.NumberFormat('tr-TR', {
        style: 'currency',
        currency: 'TRY',
        minimumFractionDigits: 2
    }).format(amount);
}

// Görsel indirme fonksiyonu
function downloadImage(imgId, filename) {
    const img = document.getElementById(imgId);
    if (!img) {
        alert('Görsel bulunamadı!');
        return;
    }
    
    // Base64 data URL'den blob oluştur
    const base64Data = img.src;
    
    // Link oluştur ve indir
    const link = document.createElement('a');
    link.href = base64Data;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Maliyet listesi indirme fonksiyonu
async function downloadCostList() {
    try {
        // html2canvas kütüphanesini dinamik yükle
        if (typeof html2canvas === 'undefined') {
            const script = document.createElement('script');
            script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
            document.head.appendChild(script);
            
            // Script yüklenene kadar bekle
            await new Promise((resolve) => {
                script.onload = resolve;
            });
        }
        
        const costContent = document.getElementById('costContent');
        if (!costContent) {
            alert('Maliyet analizi bulunamadı!');
            return;
        }
        
        // HTML'i canvas'a çevir
        const canvas = await html2canvas(costContent, {
            backgroundColor: '#ffffff',
            scale: 2, // Daha yüksek kalite için
            logging: false,
            useCORS: true
        });
        
        // Canvas'ı PNG'ye çevir ve indir
        canvas.toBlob((blob) => {
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = 'maliyet-analizi.png';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
        });
        
    } catch (error) {
        console.error('İndirme hatası:', error);
        alert('İndirme sırasında bir hata oluştu: ' + error.message);
    }
}

// Depo tipi değiştiğinde ara bağlantı profil alanlarını göster/gizle
document.addEventListener('DOMContentLoaded', function() {
    const depoTipiSelect = document.getElementById('depo_tipi');
    const araBaglantiMesafeLabel = document.getElementById('ara_baglanti_mesafe_label');
    const araBaglantiProfilGroup = document.getElementById('ara_baglanti_profil_group');
    
    function updateAraBaglantiVisibility() {
        if (depoTipiSelect.value === 'kapalı') {
            // Kapalı depo: Ara bağlantı profilleri göster
            araBaglantiProfilGroup.style.display = 'block';
            araBaglantiMesafeLabel.innerHTML = 'Ara Bağlantı Mesafesi - h (metre)<br><small style="color: #666; font-size: 12px;">Zeminden başlayarak bu mesafe ile yatay bağlantılar eklenecek (yeşil)</small>';
        } else {
            // Açık depo: Ara bağlantı profilleri gizle
            araBaglantiProfilGroup.style.display = 'none';
            araBaglantiMesafeLabel.innerHTML = 'Ara Bağlantı Mesafesi - h (metre)<br><small style="color: #666; font-size: 12px;">Çatı üstü profiller için kullanılacak mesafe</small>';
        }
    }
    
    depoTipiSelect.addEventListener('change', updateAraBaglantiVisibility);
    
    // İlk yükleme
    updateAraBaglantiVisibility();
});

