"""
Depo Tasarım Web Uygulaması - FastAPI Ana Dosyası
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import uvicorn

from models import TasarimGirdisi
from services.calculator import hesaplama_yap
from services.designer import tasarim_olustur

# FastAPI uygulaması
app = FastAPI(
    title="Depo Tasarım ve Maliyet Hesaplama",
    description="Çelik yapı depo/samanlık/ahır tasarımı ve maliyet hesaplama sistemi",
    version="1.0.0"
)

# Validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed messages"""
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(x) for x in error["loc"])
        message = error["msg"]
        errors.append(f"{field}: {message}")
    
    error_message = "\n".join(errors)
    print(f"VALIDATION ERROR:\n{error_message}")
    
    return JSONResponse(
        status_code=400,
        content={
            "error": "Geçersiz form verisi",
            "details": errors
        }
    )

# Statik dosyalar (CSS, JS, resimler)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Şablonlar (HTML)
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def ana_sayfa(request: Request):
    """Ana sayfa - form gösterimi"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/hesapla")
async def hesaplama_endpoint(girdi: TasarimGirdisi):
    """
    Maliyet ve malzeme hesaplama API endpoint'i
    
    Args:
        girdi: Kullanıcıdan alınan tasarım parametreleri
        
    Returns:
        Malzeme listesi, toplam maliyet ve notlar
    """
    try:
        sonuc = hesaplama_yap(girdi)
        return JSONResponse(content=sonuc.dict())
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": f"Hesaplama hatası: {str(e)}"}
        )


@app.post("/api/tasarim")
async def tasarim_endpoint(girdi: TasarimGirdisi):
    """
    3D/2D görselleştirme API endpoint'i
    
    Args:
        girdi: Kullanıcıdan alınan tasarım parametreleri
        
    Returns:
        Base64 encoded görsel dosyaları (izometrik ve plan)
    """
    try:
        gorsel = tasarim_olustur(girdi)
        return JSONResponse(content=gorsel)
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": f"Tasarım oluşturma hatası: {str(e)}"}
        )


@app.post("/full-report")
async def full_report_endpoint(girdi: TasarimGirdisi):
    """
    Tam rapor endpoint'i - hem hesaplama hem tasarım
    
    Args:
        girdi: Kullanıcıdan alınan tasarım parametreleri
        
    Returns:
        Hesaplama ve tasarım sonuçlarını içeren birleşik rapor
    """
    try:
        # Hesaplama yap
        hesaplama_sonuc = hesaplama_yap(girdi)
        
        # Tasarım oluştur
        tasarim_sonuc = tasarim_olustur(girdi)
        
        return JSONResponse(content={
            "hesaplama": hesaplama_sonuc.dict(),
            "tasarim": tasarim_sonuc
        })
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR: {error_detail}")  # Log to console
        return JSONResponse(
            status_code=400,
            content={"error": f"Rapor oluşturma hatası: {str(e)}", "detail": error_detail}
        )


@app.get("/health")
async def health_check():
    """Sağlık kontrolü endpoint'i"""
    return {"status": "ok", "message": "Uygulama çalışıyor"}


if __name__ == "__main__":
    # Uygulamayı başlat
    print("🏗️  Depo Tasarım Uygulaması Başlatılıyor...")
    print("📍 Adres: http://localhost:8000")
    print("📖 API Dokümantasyonu: http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Kod değişikliklerinde otomatik yeniden başlatma
        log_level="info"
    )

