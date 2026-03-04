// Köşebent seçim paneli için JavaScript - Kompakt Plan Görünümü

// Seçili aralıkları saklamak için
let secilenKosebentler = {
    sag_yan: [],
    sol_yan: [],
    on_cephe: [],
    arka_cephe: [],
    cati_makasi: []
};

// Köşebent seçim panelini çiz
function kosebentPaneliCiz() {
    const form = document.getElementById('calculationForm');
    const boyInput = form.querySelector('#boy');
    const enInput = form.querySelector('#en');
    const direkAraligInput = form.querySelector('#direk_araligi');
    const direkSayisiInput = form.querySelector('#direk_sayisi');

    const boy = parseFloat(boyInput.value);
    const en = parseFloat(enInput.value);
    let direkAraligi = parseFloat(direkAraligInput.value);
    const direkSayisi = parseInt(direkSayisiInput.value);
    const onDirekSayisi = parseInt(form.querySelector('#on_direk_sayisi')?.value) || 0;
    const arkaDirekSayisi = parseInt(form.querySelector('#arka_direk_sayisi')?.value) || 0;

    if (!boy || boy <= 0) return;
    if (!en || en <= 0) return;

    // Direk aralığı hesaplama (yan direkler için)
    if (direkSayisi && direkSayisi > 1) {
        direkAraligi = boy / (direkSayisi - 1);
    } else if (!direkAraligi || direkAraligi <= 0) {
        direkAraligi = 5.0;
    }

    const adetYan = Math.floor(boy / direkAraligi) + 1;
    
    // Ön ve arka cephe aralık sayıları
    // Ara direkler + 2 köşe direği = Toplam direk sayısı
    // Toplam direk - 1 = Aralık sayısı
    const adetOn = onDirekSayisi + 2;  // Örn: 3 ara direk + 2 köşe = 5 direk = 4 aralık
    const adetArka = arkaDirekSayisi + 2;

    const svg = document.getElementById('kosebentSvg');
    svg.innerHTML = '';

    // Kompakt SVG boyutları
    const padding = 40;
    const depoWidth = 200;
    const depoHeight = 280;
    
    const centerX = padding + depoWidth / 2;
    const centerY = padding + depoHeight / 2;
    const startX = centerX - depoWidth / 2;
    const startY = centerY - depoHeight / 2;

    const totalWidth = padding * 2 + depoWidth;
    const totalHeight = padding * 2 + depoHeight;

    svg.setAttribute('width', totalWidth);
    svg.setAttribute('height', totalHeight);
    svg.setAttribute('viewBox', `0 0 ${totalWidth} ${totalHeight}`);

    // Ana depo dikdörtgeni
    const depoRect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    depoRect.setAttribute('x', startX);
    depoRect.setAttribute('y', startY);
    depoRect.setAttribute('width', depoWidth);
    depoRect.setAttribute('height', depoHeight);
    depoRect.setAttribute('fill', '#37474f');
    depoRect.setAttribute('stroke', '#546e7a');
    depoRect.setAttribute('stroke-width', '2');
    svg.appendChild(depoRect);

    // Ön cephe label (üst)
    const onLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    onLabel.setAttribute('x', centerX);
    onLabel.setAttribute('y', startY - 8);
    onLabel.setAttribute('text-anchor', 'middle');
    onLabel.setAttribute('font-size', '11');
    onLabel.setAttribute('font-weight', 'bold');
    onLabel.setAttribute('fill', '#90caf9');
    onLabel.textContent = `ÖN (${boy.toFixed(1)}m)`;
    svg.appendChild(onLabel);

    // Arka cephe label (alt)
    const arkaLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    arkaLabel.setAttribute('x', centerX);
    arkaLabel.setAttribute('y', startY + depoHeight + 18);
    arkaLabel.setAttribute('text-anchor', 'middle');
    arkaLabel.setAttribute('font-size', '11');
    arkaLabel.setAttribute('font-weight', 'bold');
    arkaLabel.setAttribute('fill', '#90caf9');
    arkaLabel.textContent = `ARKA (${boy.toFixed(1)}m)`;
    svg.appendChild(arkaLabel);

    const yanWidth = 25;
    const onArkaHeight = 20;

    // SAĞ YAN (sağ kenar - dikey)
    const sagYanHeight = depoHeight / (adetYan - 1);
    for (let i = 0; i < adetYan - 1; i++) {
        const y = startY + i * sagYanHeight;
        
        const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        rect.setAttribute('x', startX + depoWidth);
        rect.setAttribute('y', y);
        rect.setAttribute('width', yanWidth);
        rect.setAttribute('height', sagYanHeight);
        rect.setAttribute('fill', secilenKosebentler.sag_yan.includes(i) ? '#9b59b6' : '#78909c');
        rect.setAttribute('stroke', '#455a64');
        rect.setAttribute('stroke-width', '1');
        rect.setAttribute('rx', '2');
        rect.style.cursor = 'pointer';
        rect.style.transition = 'fill 0.2s';
        
        rect.addEventListener('click', () => toggleKosebent('sag_yan', i));
        rect.addEventListener('mouseenter', function() {
            if (!secilenKosebentler.sag_yan.includes(i)) {
                this.setAttribute('fill', '#90a4ae');
            }
        });
        rect.addEventListener('mouseleave', function() {
            if (!secilenKosebentler.sag_yan.includes(i)) {
                this.setAttribute('fill', '#78909c');
            }
        });
        
        svg.appendChild(rect);

        // Numara
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', startX + depoWidth + yanWidth / 2);
        text.setAttribute('y', y + sagYanHeight / 2 + 4);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('font-weight', 'bold');
        text.setAttribute('fill', secilenKosebentler.sag_yan.includes(i) ? '#fff' : '#263238');
        text.setAttribute('pointer-events', 'none');
        text.textContent = i + 1;
        svg.appendChild(text);
    }

    // SAĞ YAN label (dikey)
    const sagLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    sagLabel.setAttribute('x', startX + depoWidth + yanWidth + 8);
    sagLabel.setAttribute('y', centerY);
    sagLabel.setAttribute('text-anchor', 'middle');
    sagLabel.setAttribute('font-size', '9');
    sagLabel.setAttribute('font-weight', 'bold');
    sagLabel.setAttribute('fill', '#b0bec5');
    sagLabel.setAttribute('transform', `rotate(90, ${startX + depoWidth + yanWidth + 8}, ${centerY})`);
    sagLabel.textContent = `SAĞ YAN (${en.toFixed(1)}m)`;
    svg.appendChild(sagLabel);

    // SOL YAN (sol kenar - dikey)
    for (let i = 0; i < adetYan - 1; i++) {
        const y = startY + i * sagYanHeight;
        
        const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        rect.setAttribute('x', startX - yanWidth);
        rect.setAttribute('y', y);
        rect.setAttribute('width', yanWidth);
        rect.setAttribute('height', sagYanHeight);
        rect.setAttribute('fill', secilenKosebentler.sol_yan.includes(i) ? '#9b59b6' : '#78909c');
        rect.setAttribute('stroke', '#455a64');
        rect.setAttribute('stroke-width', '1');
        rect.setAttribute('rx', '2');
        rect.style.cursor = 'pointer';
        rect.style.transition = 'fill 0.2s';
        
        rect.addEventListener('click', () => toggleKosebent('sol_yan', i));
        rect.addEventListener('mouseenter', function() {
            if (!secilenKosebentler.sol_yan.includes(i)) {
                this.setAttribute('fill', '#90a4ae');
            }
        });
        rect.addEventListener('mouseleave', function() {
            if (!secilenKosebentler.sol_yan.includes(i)) {
                this.setAttribute('fill', '#78909c');
            }
        });
        
        svg.appendChild(rect);

        // Numara
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', startX - yanWidth / 2);
        text.setAttribute('y', y + sagYanHeight / 2 + 4);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('font-weight', 'bold');
        text.setAttribute('fill', secilenKosebentler.sol_yan.includes(i) ? '#fff' : '#263238');
        text.setAttribute('pointer-events', 'none');
        text.textContent = i + 1;
        svg.appendChild(text);
    }

    // SOL YAN label (dikey)
    const solLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    solLabel.setAttribute('x', startX - yanWidth - 8);
    solLabel.setAttribute('y', centerY);
    solLabel.setAttribute('text-anchor', 'middle');
    solLabel.setAttribute('font-size', '9');
    solLabel.setAttribute('font-weight', 'bold');
    solLabel.setAttribute('fill', '#b0bec5');
    solLabel.setAttribute('transform', `rotate(-90, ${startX - yanWidth - 8}, ${centerY})`);
    solLabel.textContent = `SOL YAN (${en.toFixed(1)}m)`;
    svg.appendChild(solLabel);

    // ÖN CEPHE (üst kenar - yatay)
    const onCepheWidth = depoWidth / (adetOn - 1);
    for (let i = 0; i < adetOn - 1; i++) {
        const x = startX + i * onCepheWidth;
        
        const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        rect.setAttribute('x', x);
        rect.setAttribute('y', startY - onArkaHeight);
        rect.setAttribute('width', onCepheWidth);
        rect.setAttribute('height', onArkaHeight);
        rect.setAttribute('fill', secilenKosebentler.on_cephe.includes(i) ? '#9b59b6' : '#78909c');
        rect.setAttribute('stroke', '#455a64');
        rect.setAttribute('stroke-width', '1');
        rect.setAttribute('rx', '2');
        rect.style.cursor = 'pointer';
        rect.style.transition = 'fill 0.2s';
        
        rect.addEventListener('click', () => toggleKosebent('on_cephe', i));
        rect.addEventListener('mouseenter', function() {
            if (!secilenKosebentler.on_cephe.includes(i)) {
                this.setAttribute('fill', '#90a4ae');
            }
        });
        rect.addEventListener('mouseleave', function() {
            if (!secilenKosebentler.on_cephe.includes(i)) {
                this.setAttribute('fill', '#78909c');
            }
        });
        
        svg.appendChild(rect);

        // Numara
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', x + onCepheWidth / 2);
        text.setAttribute('y', startY - onArkaHeight / 2 + 4);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('font-weight', 'bold');
        text.setAttribute('fill', secilenKosebentler.on_cephe.includes(i) ? '#fff' : '#263238');
        text.setAttribute('pointer-events', 'none');
        text.textContent = i + 1;
        svg.appendChild(text);
    }

    // ARKA CEPHE (alt kenar - yatay)
    const arkaCepheWidth = depoWidth / (adetArka - 1);
    for (let i = 0; i < adetArka - 1; i++) {
        const x = startX + i * arkaCepheWidth;
        
        const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        rect.setAttribute('x', x);
        rect.setAttribute('y', startY + depoHeight);
        rect.setAttribute('width', onCepheWidth);
        rect.setAttribute('height', onArkaHeight);
        rect.setAttribute('fill', secilenKosebentler.arka_cephe.includes(i) ? '#9b59b6' : '#78909c');
        rect.setAttribute('stroke', '#455a64');
        rect.setAttribute('stroke-width', '1');
        rect.setAttribute('rx', '2');
        rect.style.cursor = 'pointer';
        rect.style.transition = 'fill 0.2s';
        
        rect.addEventListener('click', () => toggleKosebent('arka_cephe', i));
        rect.addEventListener('mouseenter', function() {
            if (!secilenKosebentler.arka_cephe.includes(i)) {
                this.setAttribute('fill', '#90a4ae');
            }
        });
        rect.addEventListener('mouseleave', function() {
            if (!secilenKosebentler.arka_cephe.includes(i)) {
                this.setAttribute('fill', '#78909c');
            }
        });
        
        svg.appendChild(rect);

        // Numara
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', x + onCepheWidth / 2);
        text.setAttribute('y', startY + depoHeight + onArkaHeight / 2 + 4);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('font-weight', 'bold');
        text.setAttribute('fill', secilenKosebentler.arka_cephe.includes(i) ? '#fff' : '#263238');
        text.setAttribute('pointer-events', 'none');
        text.textContent = i + 1;
        svg.appendChild(text);
    }

    // ÇATI MAKASI (merkez - dikey, kompakt)
    const catiMakasiWidth = 50;
    const catiMakasiTotalHeight = depoHeight * 0.6;
    const catiMakasiX = centerX - catiMakasiWidth / 2;
    const catiMakasiStartY = centerY - catiMakasiTotalHeight / 2;

    // Çatı makası label
    const catiLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    catiLabel.setAttribute('x', centerX);
    catiLabel.setAttribute('y', catiMakasiStartY - 5);
    catiLabel.setAttribute('text-anchor', 'middle');
    catiLabel.setAttribute('font-size', '10');
    catiLabel.setAttribute('font-weight', 'bold');
    catiLabel.setAttribute('fill', '#00bcd4');
    catiLabel.textContent = 'ÇATI MAKASI';
    svg.appendChild(catiLabel);

    // Çatı makası aralıkları
    const catiIntervalHeight = catiMakasiTotalHeight / (adetYan - 1);
    for (let i = 0; i < adetYan - 1; i++) {
        const y = catiMakasiStartY + i * catiIntervalHeight;
        
        const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        rect.setAttribute('x', catiMakasiX);
        rect.setAttribute('y', y);
        rect.setAttribute('width', catiMakasiWidth);
        rect.setAttribute('height', catiIntervalHeight - 2);
        rect.setAttribute('fill', secilenKosebentler.cati_makasi.includes(i) ? '#00bcd4' : '#455a64');
        rect.setAttribute('stroke', '#00bcd4');
        rect.setAttribute('stroke-width', '1');
        rect.setAttribute('rx', '3');
        rect.style.cursor = 'pointer';
        rect.style.transition = 'fill 0.2s';
        
        rect.addEventListener('click', () => toggleKosebent('cati_makasi', i));
        rect.addEventListener('mouseenter', function() {
            if (!secilenKosebentler.cati_makasi.includes(i)) {
                this.setAttribute('fill', '#546e7a');
            }
        });
        rect.addEventListener('mouseleave', function() {
            if (!secilenKosebentler.cati_makasi.includes(i)) {
                this.setAttribute('fill', '#455a64');
            }
        });
        
        svg.appendChild(rect);

        // Numara
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', centerX);
        text.setAttribute('y', y + catiIntervalHeight / 2 + 3);
        text.setAttribute('text-anchor', 'middle');
        text.setAttribute('font-size', '10');
        text.setAttribute('font-weight', 'bold');
        text.setAttribute('fill', secilenKosebentler.cati_makasi.includes(i) ? '#fff' : '#b0bec5');
        text.setAttribute('pointer-events', 'none');
        text.textContent = i + 1;
        svg.appendChild(text);
    }

    updateHiddenInput();
}

// Köşebent seçimini aç/kapat
function toggleKosebent(key, index) {
    const arr = secilenKosebentler[key];
    const idx = arr.indexOf(index);
    
    if (idx > -1) {
        arr.splice(idx, 1);
    } else {
        arr.push(index);
    }
    
    kosebentPaneliCiz();
}

// Tümünü seç
function selectAllKosebent() {
    const form = document.getElementById('calculationForm');
    const boy = parseFloat(form.querySelector('#boy').value);
    const en = parseFloat(form.querySelector('#en').value);
    let direkAraligi = parseFloat(form.querySelector('#direk_araligi').value);
    const direkSayisi = parseInt(form.querySelector('#direk_sayisi').value);
    const onDirekSayisi = parseInt(form.querySelector('#on_direk_sayisi')?.value) || 0;
    const arkaDirekSayisi = parseInt(form.querySelector('#arka_direk_sayisi')?.value) || 0;

    if (!boy || !en) return;

    if (direkSayisi && direkSayisi > 1) {
        direkAraligi = boy / (direkSayisi - 1);
    } else if (!direkAraligi || direkAraligi <= 0) {
        direkAraligi = 5.0;
    }

    const adetYan = Math.floor(boy / direkAraligi) + 1;
    const adetOn = onDirekSayisi + 2;  // Ara direkler + 2 köşe direği
    const adetArka = arkaDirekSayisi + 2;

    secilenKosebentler.sag_yan = Array.from({length: adetYan - 1}, (_, i) => i);
    secilenKosebentler.sol_yan = Array.from({length: adetYan - 1}, (_, i) => i);
    secilenKosebentler.on_cephe = Array.from({length: adetOn - 1}, (_, i) => i);
    secilenKosebentler.arka_cephe = Array.from({length: adetArka - 1}, (_, i) => i);
    secilenKosebentler.cati_makasi = Array.from({length: adetYan - 1}, (_, i) => i);

    kosebentPaneliCiz();
}

// Tümünü temizle
function clearAllKosebent() {
    secilenKosebentler = {
        sag_yan: [],
        sol_yan: [],
        on_cephe: [],
        arka_cephe: [],
        cati_makasi: []
    };
    kosebentPaneliCiz();
}

// Hidden input'u güncelle
function updateHiddenInput() {
    const input = document.getElementById('kosebent_secili_araliklar');
    input.value = JSON.stringify(secilenKosebentler);
}

// Form değişikliklerini dinle
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('calculationForm');
    const inputs = ['boy', 'en', 'direk_araligi', 'direk_sayisi'];
    
    inputs.forEach(id => {
        const input = form.querySelector(`#${id}`);
        if (input) {
            input.addEventListener('input', () => {
                kosebentPaneliCiz();
            });
        }
    });

    // Checkbox değişikliklerini dinle
    const checkbox = document.getElementById('kosebent_kullan');
    if (checkbox) {
        checkbox.addEventListener('change', function() {
            const panel = document.getElementById('kosebent_selection_panel');
            if (panel) {
                panel.style.display = this.checked ? 'block' : 'none';
            }
        });
    }

    // İlk çizim
    setTimeout(kosebentPaneliCiz, 100);
});
