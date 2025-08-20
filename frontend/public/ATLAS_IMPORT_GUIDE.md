# 🚀 GUÍA COMPLETA: IMPORTAR DAILYPATH A MONGODB ATLAS

## 📊 RESUMEN DE DATOS
- **users**: 57 usuarios
- **goals**: 45 metas  
- **ai_strategies**: 35 estrategias IA
- **checkpoints**: 276 checkpoints
- **progress_entries**: 6 entradas de progreso
- **support_tickets**: 2 tickets de soporte

## 🏗️ PASOS PARA CREAR EN ATLAS

### **Paso 1: Crear Base de Datos**
1. Ve a https://cloud.mongodb.com/
2. Accede a tu cluster "DailyPath"  
3. Haz clic en **"Browse Collections"**
4. Haz clic en **"Add My Own Data"**
5. **Database name:** `dailypath`
6. **Collection name:** `users`
7. Haz clic en **"Create"**

### **Paso 2: Importar Colecciones (EN ESTE ORDEN)**

#### **1. 👥 USERS (Usuarios)**
- Colección: `users`
- Archivo: `users.json`
- Documentos: 57

**Proceso:**
1. En la colección `users`
2. **Add Data** → **Import JSON or CSV file**
3. Selecciona **JSON**
4. Sube `users.json`
5. **Import**

#### **2. 🎯 GOALS (Metas)**
- Colección: `goals` (crear nueva)
- Archivo: `goals.json`  
- Documentos: 45

#### **3. 🧠 AI_STRATEGIES (Estrategias IA)**
- Colección: `ai_strategies` (crear nueva)
- Archivo: `ai_strategies.json`
- Documentos: 35

#### **4. ✅ CHECKPOINTS (Puntos de Control)**
- Colección: `checkpoints` (crear nueva)
- Archivo: `checkpoints.json`
- Documentos: 276

#### **5. 📈 PROGRESS_ENTRIES (Progreso)**
- Colección: `progress_entries` (crear nueva)
- Archivo: `progress_entries.json`
- Documentos: 6

#### **6. 🎫 SUPPORT_TICKETS (Tickets)**
- Colección: `support_tickets` (crear nueva)
- Archivo: `support_tickets.json`
- Documentos: 2

## ✅ VERIFICACIÓN FINAL

En Atlas, deberías ver:
```
📁 dailypath (database)
  ├── 👥 users (57 docs)
  ├── 🎯 goals (45 docs)  
  ├── 🧠 ai_strategies (35 docs)
  ├── ✅ checkpoints (276 docs)
  ├── 📈 progress_entries (6 docs)
  └── 🎫 support_tickets (2 docs)
```

**Total: 421 documentos**

## 🔍 ESTRUCTURA DE DATOS

### **Users** - Información de usuarios
```json
{
  "id": "user_uuid",
  "name": "Nombre Usuario",
  "email": "email@example.com", 
  "role": "admin|user",
  "created_at": "2024-08-17"
}
```

### **Goals** - Metas de usuarios  
```json
{
  "id": "goal_uuid",
  "user_id": "user_uuid",
  "title": "Título de la meta",
  "description": "Descripción detallada",
  "category": "health|career|finance|education|personal",
  "status": "active|completed|paused|abandoned"
}
```

### **AI_Strategies** - Estrategias generadas por IA
```json
{
  "id": "strategy_uuid", 
  "goal_id": "goal_uuid",
  "strategy_text": "Estrategia completa generada por IA",
  "steps": ["paso1", "paso2", "paso3"]
}
```

### **Checkpoints** - Puntos de control semanales
```json
{
  "id": "checkpoint_uuid",
  "goal_id": "goal_uuid", 
  "title": "Título del checkpoint",
  "week_number": 1,
  "is_completed": false,
  "target_date": "2024-08-24"
}
```

## 🎯 CONSEJOS IMPORTANTES

1. **Orden de importación**: Importa USERS primero, luego GOALS, después el resto
2. **Validación**: Verifica el número de documentos después de cada importación
3. **Formato**: Los archivos .json están en formato JSONL (una línea por documento)
4. **Revisión**: Usa los archivos .csv para revisar los datos antes de importar

## 🆘 SOLUCIÓN DE PROBLEMAS

**Error: "Formato JSON inválido"**
- Asegúrate de seleccionar "JSON" como formato
- Los archivos están en formato JSONL (correcto para Atlas)

**Faltan documentos**
- Verifica que el archivo se subió completamente
- Revisa el log de importación en Atlas

**Relaciones rotas**
- Asegúrate de importar USERS antes que GOALS
- Los IDs se mantienen consistentes entre colecciones