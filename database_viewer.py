#!/usr/bin/env python3

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from motor.motor_asyncio import AsyncIOMotorClient
import os
import json
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# Cargar configuración
load_dotenv('backend/.env')

app = FastAPI(title="DailyPath Database Viewer")

# Permitir CORS para acceso desde navegador
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a MongoDB
mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']
client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>DailyPath Database Viewer</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                     color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
            .collection { background: white; margin: 15px 0; padding: 20px; 
                         border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .collection h3 { color: #333; margin: 0 0 10px 0; }
            .stats { color: #666; margin-bottom: 15px; }
            .btn { background: #667eea; color: white; padding: 8px 16px; 
                   text-decoration: none; border-radius: 5px; margin: 5px; display: inline-block; }
            .btn:hover { background: #5a67d8; }
            .data { background: #f8f9fa; padding: 15px; border-radius: 5px; 
                   font-family: monospace; white-space: pre-wrap; max-height: 300px; overflow-y: auto; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎯 DailyPath Database Viewer</h1>
                <p>Visualización en tiempo real de la base de datos</p>
            </div>
            <div id="collections"></div>
        </div>
        
        <script>
            async function loadCollections() {
                const response = await fetch('/collections');
                const collections = await response.json();
                
                const container = document.getElementById('collections');
                container.innerHTML = '';
                
                for (const [name, info] of Object.entries(collections)) {
                    const div = document.createElement('div');
                    div.className = 'collection';
                    div.innerHTML = `
                        <h3>📋 ${name.toUpperCase()}</h3>
                        <div class="stats">📊 ${info.count} documentos</div>
                        <a href="#" class="btn" onclick="loadData('${name}')">Ver Datos</a>
                        <a href="#" class="btn" onclick="loadSample('${name}')">Ver Ejemplo</a>
                        <div id="data-${name}" class="data" style="display:none;"></div>
                    `;
                    container.appendChild(div);
                }
            }
            
            async function loadData(collection) {
                const response = await fetch(`/collection/${collection}`);
                const data = await response.json();
                
                const dataDiv = document.getElementById(`data-${collection}`);
                dataDiv.style.display = 'block';
                dataDiv.textContent = JSON.stringify(data, null, 2);
            }
            
            async function loadSample(collection) {
                const response = await fetch(`/collection/${collection}/sample`);
                const data = await response.json();
                
                const dataDiv = document.getElementById(`data-${collection}`);
                dataDiv.style.display = 'block';
                dataDiv.textContent = JSON.stringify(data, null, 2);
            }
            
            // Cargar datos al inicio
            loadCollections();
            
            // Recargar cada 10 segundos
            setInterval(loadCollections, 10000);
        </script>
    </body>
    </html>
    """

@app.get("/collections")
async def get_collections():
    collections = await db.list_collection_names()
    result = {}
    
    for collection_name in collections:
        count = await db[collection_name].count_documents({})
        result[collection_name] = {"count": count}
    
    return result

@app.get("/collection/{collection_name}")
async def get_collection_data(collection_name: str):
    cursor = db[collection_name].find({}).limit(50)  # Límite para rendimiento
    documents = []
    
    async for doc in cursor:
        if '_id' in doc:
            del doc['_id']
        documents.append(doc)
    
    return documents

@app.get("/collection/{collection_name}/sample")
async def get_collection_sample(collection_name: str):
    doc = await db[collection_name].find_one({})
    if doc and '_id' in doc:
        del doc['_id']
    
    return doc or {}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)