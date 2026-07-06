import os
import requests
from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")

app = FastAPI(title="Bridge Chatbot - WhatsApp & Notion")

class Pedido(BaseModel):
    telefono: str
    categoria: str
    detalles: str

# --- MÓDULO NOTION (Ya probado) ---
@app.post("/crear-tarjeta-notion")
async def crear_tarjeta_notion(pedido: Pedido):
    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }
    data = {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "Teléfono": {"title": [{"text": {"content": pedido.telefono}}]},
            "Categoría": {"rich_text": [{"text": {"content": pedido.categoria}}]},
            "Detalles": {"rich_text": [{"text": {"content": pedido.detalles}}]}
        }
    }
    respuesta = requests.post(url, headers=headers, json=data)
    if respuesta.status_code == 200:
        return {"status": "success", "message": "Tarjeta creada"}
    raise HTTPException(status_code=respuesta.status_code, detail=respuesta.text)


# --- MÓDULO WHATSAPP: 1. VERIFICACIÓN DEL WEBHOOK (Petición GET) ---
# Meta exige este endpoint para comprobar que el servidor te pertenece y está activo.
@app.get("/webhook")
async def verificar_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: int = Query(None, alias="hub.challenge")
):
    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("¡Webhook verificado exitosamente por Meta!")
        return challenge
    else:
        raise HTTPException(status_code=403, detail="Token de verificación inválido")


# --- MÓDULO WHATSAPP: 2. RECEPCIÓN DE MENSAJES (Petición POST) ---
# Aquí es donde Meta enviará los mensajes, imágenes y audios que los clientes manden.
@app.post("/webhook")
async def recibir_mensaje(request: Request):
    payload = await request.json()
    
    # Imprime en la terminal todo lo que envía WhatsApp para poder analizar su estructura
    print("Payload recibido de WhatsApp:", payload)
    
    # Por ahora, respondemos con un 200 OK a Meta para que sepa que recibimos el paquete
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"mensaje": "Servidor listo para integraciones"}
