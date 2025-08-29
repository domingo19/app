from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, date, timezone
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Helper functions for MongoDB date serialization
def prepare_for_mongo(data):
    if isinstance(data.get('data_prossimo_rinnovo'), date):
        data['data_prossimo_rinnovo'] = data['data_prossimo_rinnovo'].isoformat()
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item.get('data_prossimo_rinnovo'), str):
        item['data_prossimo_rinnovo'] = datetime.fromisoformat(item['data_prossimo_rinnovo']).date()
    if isinstance(item.get('created_at'), str):
        item['created_at'] = datetime.fromisoformat(item['created_at'])
    return item

# Enums
class TipoRinnovo(str, Enum):
    SETTIMANALE = "settimanale"
    MENSILE = "mensile"
    TRIMESTRALE = "trimestrale"
    SEMESTRALE = "semestrale"
    ANNUALE = "annuale"
    PERSONALIZZATO = "personalizzato"

class CategoriaAbbonamento(str, Enum):
    STREAMING = "streaming"
    SOFTWARE = "software"
    GAMING = "gaming"
    FITNESS = "fitness"
    MUSICA = "musica"
    NEWS = "news"
    CLOUD = "cloud"
    ALTRO = "altro"

class MetodoPagamento(str, Enum):
    CARTA_CREDITO = "carta_credito"
    CARTA_DEBITO = "carta_debito"
    PAYPAL = "paypal"
    BONIFICO = "bonifico"
    ALTRO = "altro"

# Models
class Abbonamento(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    prezzo: float
    data_prossimo_rinnovo: date
    tipo_rinnovo: TipoRinnovo
    giorni_personalizzati: Optional[int] = None  # per tipo_rinnovo PERSONALIZZATO
    si_rinnova: bool = True  # False per abbonamenti che scadono senza rinnovarsi
    categoria: CategoriaAbbonamento
    descrizione: Optional[str] = None
    metodo_pagamento: MetodoPagamento
    attivo: bool = True
    notifica_inviata: bool = False  # per tracciare se la notifica è già stata inviata
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AbbonamentoCreate(BaseModel):
    nome: str
    prezzo: float
    data_prossimo_rinnovo: date
    tipo_rinnovo: TipoRinnovo
    giorni_personalizzati: Optional[int] = None
    si_rinnova: bool = True
    categoria: CategoriaAbbonamento
    descrizione: Optional[str] = None
    metodo_pagamento: MetodoPagamento

class AbbonamentoUpdate(BaseModel):
    nome: Optional[str] = None
    prezzo: Optional[float] = None
    data_prossimo_rinnovo: Optional[date] = None
    tipo_rinnovo: Optional[TipoRinnovo] = None
    giorni_personalizzati: Optional[int] = None
    si_rinnova: Optional[bool] = None
    categoria: Optional[CategoriaAbbonamento] = None
    descrizione: Optional[str] = None
    metodo_pagamento: Optional[MetodoPagamento] = None
    attivo: Optional[bool] = None

# Routes
@api_router.get("/")
async def root():
    return {"message": "Subscription Alert API"}

@api_router.post("/abbonamenti", response_model=Abbonamento)
async def create_abbonamento(abbonamento_data: AbbonamentoCreate):
    abbonamento_dict = abbonamento_data.dict()
    abbonamento = Abbonamento(**abbonamento_dict)
    
    # Prepare for MongoDB storage
    mongo_data = prepare_for_mongo(abbonamento.dict())
    await db.abbonamenti.insert_one(mongo_data)
    return abbonamento

@api_router.get("/abbonamenti", response_model=List[Abbonamento])
async def get_abbonamenti():
    abbonamenti = await db.abbonamenti.find({"attivo": True}).to_list(1000)
    return [Abbonamento(**parse_from_mongo(abb)) for abb in abbonamenti]

@api_router.get("/abbonamenti/{abbonamento_id}", response_model=Abbonamento)
async def get_abbonamento(abbonamento_id: str):
    abbonamento = await db.abbonamenti.find_one({"id": abbonamento_id, "attivo": True})
    if not abbonamento:
        raise HTTPException(status_code=404, detail="Abbonamento non trovato")
    return Abbonamento(**parse_from_mongo(abbonamento))

@api_router.put("/abbonamenti/{abbonamento_id}", response_model=Abbonamento)
async def update_abbonamento(abbonamento_id: str, update_data: AbbonamentoUpdate):
    # Get existing abbonamento
    existing = await db.abbonamenti.find_one({"id": abbonamento_id, "attivo": True})
    if not existing:
        raise HTTPException(status_code=404, detail="Abbonamento non trovato")
    
    # Update only provided fields
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if update_dict:
        update_dict = prepare_for_mongo(update_dict)
        await db.abbonamenti.update_one({"id": abbonamento_id}, {"$set": update_dict})
    
    # Return updated abbonamento
    updated = await db.abbonamenti.find_one({"id": abbonamento_id})
    return Abbonamento(**parse_from_mongo(updated))

@api_router.delete("/abbonamenti/{abbonamento_id}")
async def delete_abbonamento(abbonamento_id: str):
    result = await db.abbonamenti.update_one(
        {"id": abbonamento_id}, 
        {"$set": {"attivo": False}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Abbonamento non trovato")
    return {"message": "Abbonamento eliminato"}

@api_router.get("/abbonamenti/prossimi-rinnovi/{giorni}")
async def get_prossimi_rinnovi(giorni: int = 1):
    """Ottieni abbonamenti che scadono/si rinnovano nei prossimi X giorni"""
    from datetime import timedelta
    
    data_limite = date.today() + timedelta(days=giorni)
    abbonamenti = await db.abbonamenti.find({
        "attivo": True,
        "data_prossimo_rinnovo": {"$lte": data_limite.isoformat()}
    }).to_list(1000)
    
    return [Abbonamento(**parse_from_mongo(abb)) for abb in abbonamenti]

@api_router.get("/statistiche")
async def get_statistiche():
    """Statistiche generali degli abbonamenti"""
    abbonamenti = await db.abbonamenti.find({"attivo": True}).to_list(1000)
    
    if not abbonamenti:
        return {
            "totale_abbonamenti": 0,
            "spesa_mensile_totale": 0,
            "spesa_annuale_totale": 0,
            "per_categoria": {},
            "prossimi_rinnovi_7_giorni": 0
        }
    
    # Calculate statistics
    spesa_mensile = 0
    per_categoria = {}
    prossimi_rinnovi = 0
    
    from datetime import timedelta
    data_limite = date.today() + timedelta(days=7)
    
    for abb in abbonamenti:
        # Parse date if it's a string
        if isinstance(abb.get('data_prossimo_rinnovo'), str):
            data_rinnovo = datetime.fromisoformat(abb['data_prossimo_rinnovo']).date()
        else:
            data_rinnovo = abb['data_prossimo_rinnovo']
        
        # Count upcoming renewals
        if data_rinnovo <= data_limite:
            prossimi_rinnovi += 1
        
        # Calculate monthly cost
        prezzo = abb['prezzo']
        tipo = abb['tipo_rinnovo']
        
        if tipo == "mensile":
            spesa_mensile += prezzo
        elif tipo == "annuale":
            spesa_mensile += prezzo / 12
        elif tipo == "trimestrale":
            spesa_mensile += prezzo / 3
        elif tipo == "semestrale":
            spesa_mensile += prezzo / 6
        elif tipo == "settimanale":
            spesa_mensile += prezzo * 4.33  # ~4.33 weeks per month
        elif tipo == "personalizzato" and abb.get('giorni_personalizzati'):
            giorni = abb['giorni_personalizzati']
            spesa_mensile += prezzo * (30 / giorni)
        
        # Count by category
        categoria = abb['categoria']
        per_categoria[categoria] = per_categoria.get(categoria, 0) + 1
    
    return {
        "totale_abbonamenti": len(abbonamenti),
        "spesa_mensile_totale": round(spesa_mensile, 2),
        "spesa_annuale_totale": round(spesa_mensile * 12, 2),
        "per_categoria": per_categoria,
        "prossimi_rinnovi_7_giorni": prossimi_rinnovi
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()