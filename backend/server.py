from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta
import hashlib
import jwt
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# OpenAI API key
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
JWT_SECRET = "your-secret-key-here"
JWT_ALGORITHM = "HS256"

# Create the main app without a prefix
app = FastAPI(title="GoalsTracker App", description="Aplicación de gestión de metas personalizadas")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# ==================== MODELS ====================

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "user"  # "user" or "admin"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    password_hash: str
    role: str = "user"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    profile: Dict[str, Any] = {}

class GoalCreate(BaseModel):
    title: str
    description: str
    category: str  # health, career, finance, education, personal
    target_date: str
    time_commitment_hours_per_week: float  # Horas por semana que dedicará
    deadline_months: int  # Plazo en meses para cumplir la meta
    metadata: Dict[str, Any] = {}

class Goal(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    description: str
    category: str
    target_date: str
    time_commitment_hours_per_week: float
    deadline_months: int
    status: str = "active"  # active, completed, paused, abandoned
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

class AIStrategy(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    user_id: str
    strategy_text: str
    steps: List[Dict[str, Any]] = []
    checkpoints: List[Dict[str, Any]] = []  # New: structured checkpoints for progress tracking
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    effectiveness_rating: Optional[int] = None

class Checkpoint(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    user_id: str
    strategy_id: str
    title: str
    description: str
    week_number: int
    target_date: str
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CheckpointUpdate(BaseModel):
    is_completed: bool
    notes: str = ""

class Checkpoint(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    user_id: str
    strategy_id: str
    title: str
    description: str
    week_number: int
    target_date: str
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ProgressEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    user_id: str
    date: str
    progress_percentage: int
    notes: str = ""
    metrics: Dict[str, Any] = {}
    mood: str = "neutral"  # motivated, struggling, neutral

class ProgressCreate(BaseModel):
    goal_id: str
    progress_percentage: int
    notes: str = ""
    metrics: Dict[str, Any] = {}
    mood: str = "neutral"

class SupportTicket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    user_name: str
    user_email: str
    subject: str
    message: str
    status: str = "open"  # open, in_progress, resolved, closed
    priority: str = "medium"  # low, medium, high, urgent
    category: str = "general"  # general, technical, goals, account
    admin_response: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None

class SupportTicketCreate(BaseModel):
    subject: str
    message: str
    category: str = "general"
    priority: str = "medium"

class AdminResponse(BaseModel):
    admin_response: str
    status: str = "resolved"

# ==================== AUTH HELPERS ====================

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hashlib.sha256(password.encode()).hexdigest() == hashed

def create_jwt_token(user_data: dict) -> str:
    payload = {
        "user_id": user_data["id"],
        "email": user_data["email"],
        "role": user_data["role"],
        "exp": datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Token inválido")
        
        user = await db.users.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=401, detail="Usuario no encontrado")
        
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Token inválido")

# ==================== AI INTEGRATION ====================

async def generate_ai_strategy(goal: Goal, user_profile: dict) -> tuple[str, List[Dict[str, Any]]]:
    """Genera estrategia personalizada usando OpenAI modelo o1 y extrae checkpoints estructurados"""
    try:
        # Create system message for goal strategy generation
        system_message = f"""Eres un coach experto en establecimiento y logro de metas. Tu trabajo es crear estrategias personalizadas y accionables para ayudar a las personas a lograr sus objetivos.

Perfil del usuario:
- Nombre: {user_profile.get('name', 'Usuario')}
- Experiencia: {user_profile.get('profile', {}).get('experience_level', 'principiante')}
- Intereses: {user_profile.get('profile', {}).get('interests', [])}

Genera una estrategia detallada, práctica y motivadora en español que incluya:
1. Análisis de la meta
2. Plan paso a paso (dividido en semanas/meses)
3. Métricas específicas de seguimiento
4. Consejos de motivación
5. Posibles obstáculos y cómo superarlos
6. Recursos recomendados

IMPORTANTE: Al final de tu respuesta, incluye una sección especial llamada "CHECKPOINTS ESTRUCTURADOS" con checkpoints semanales específicos en el siguiente formato:

CHECKPOINTS ESTRUCTURADOS:
Semana 1: [Título del checkpoint] - [Descripción específica]
Semana 2: [Título del checkpoint] - [Descripción específica]
Semana 3: [Título del checkpoint] - [Descripción específica]
...

Cada checkpoint debe ser específico, medible y alcanzable en una semana.

La respuesta debe ser clara, accionable y adaptada específicamente a esta persona y su meta."""

        # Initialize LLM chat with o1 model
        chat = LlmChat(
            api_key=OPENAI_API_KEY,
            session_id=f"goal_strategy_{goal.id}",
            system_message=system_message
        ).with_model("openai", "o1").with_max_tokens(4000)

        # Create user message with goal details
        goal_prompt = f"""
META: {goal.title}
DESCRIPCIÓN: {goal.description}
CATEGORÍA: {goal.category}
FECHA OBJETIVO: {goal.target_date}
PLAZO PARA COMPLETAR: {goal.deadline_months} meses
TIEMPO DISPONIBLE POR SEMANA: {goal.time_commitment_hours_per_week} horas
RECURSOS DISPONIBLES: {goal.metadata.get('resources_available', [])}
OBSTÁCULOS POTENCIALES: {goal.metadata.get('obstacles', [])}
NIVEL DE DIFICULTAD: {goal.metadata.get('difficulty', 'medio')}

Por favor, crea una estrategia personalizada para lograr esta meta considerando especialmente:
1. El tiempo disponible semanal de {goal.time_commitment_hours_per_week} horas
2. El plazo de {goal.deadline_months} meses para completar la meta
3. Cómo distribuir eficientemente el tiempo cada semana
4. Hitos mensuales específicos y medibles
5. Plan de contingencia si se queda atrás del cronograma
6. CHECKPOINTS ESTRUCTURADOS semanales para seguimiento de progreso
"""

        user_message = UserMessage(text=goal_prompt)
        
        # Get AI response
        response = await chat.send_message(user_message)
        
        # Extract checkpoints from the response
        checkpoints = extract_checkpoints_from_strategy(response, goal)
        
        return response, checkpoints
        
    except Exception as e:
        logging.error(f"Error generating AI strategy: {str(e)}")
        # Fallback strategy with basic checkpoints
        fallback_strategy = f"Estrategia para: {goal.title}\n\nPlan básico:\n1. Definir pasos específicos\n2. Establecer rutina diaria\n3. Monitorear progreso semanalmente\n4. Ajustar según necesidad\n\nConsejo: Mantén constancia y celebra pequeños logros."
        
        basic_checkpoints = generate_basic_checkpoints(goal)
        
        return fallback_strategy, basic_checkpoints

def extract_checkpoints_from_strategy(strategy_text: str, goal: Goal) -> List[Dict[str, Any]]:
    """Extrae checkpoints estructurados de la respuesta de IA"""
    checkpoints = []
    
    try:
        # Look for the structured checkpoints section
        if "CHECKPOINTS ESTRUCTURADOS:" in strategy_text:
            checkpoint_section = strategy_text.split("CHECKPOINTS ESTRUCTURADOS:")[1].strip()
            lines = checkpoint_section.split('\n')
            
            from datetime import datetime, timedelta
            start_date = datetime.now()
            
            week_number = 1
            for line in lines:
                line = line.strip()
                if line and line.startswith("Semana"):
                    try:
                        # Parse format: "Semana X: Title - Description"
                        parts = line.split(":", 1)
                        if len(parts) >= 2:
                            content = parts[1].strip()
                            if " - " in content:
                                title, description = content.split(" - ", 1)
                            else:
                                title = content[:50] + "..." if len(content) > 50 else content
                                description = content
                            
                            target_date = start_date + timedelta(weeks=week_number-1)
                            
                            checkpoints.append({
                                "title": title.strip(),
                                "description": description.strip(),
                                "week_number": week_number,
                                "target_date": target_date.strftime("%Y-%m-%d"),
                                "is_completed": False
                            })
                            
                            week_number += 1
                    except Exception as e:
                        logging.warning(f"Error parsing checkpoint line: {line} - {str(e)}")
                        continue
        
        # If no structured checkpoints found, generate basic ones
        if not checkpoints:
            checkpoints = generate_basic_checkpoints(goal)
            
    except Exception as e:
        logging.error(f"Error extracting checkpoints: {str(e)}")
        checkpoints = generate_basic_checkpoints(goal)
    
    return checkpoints

def generate_basic_checkpoints(goal: Goal) -> List[Dict[str, Any]]:
    """Genera checkpoints básicos si no se pueden extraer de la IA"""
    checkpoints = []
    
    try:
        total_weeks = goal.deadline_months * 4  # Aproximadamente 4 semanas por mes
        weeks_to_generate = min(total_weeks, 16)  # Máximo 16 checkpoints
        
        from datetime import datetime, timedelta
        start_date = datetime.now()
        
        for week in range(1, weeks_to_generate + 1):
            target_date = start_date + timedelta(weeks=week-1)
            
            if week == 1:
                title = "Planificación y preparación inicial"
                description = f"Dedicar {goal.time_commitment_hours_per_week}h a establecer bases para {goal.title}"
            elif week <= weeks_to_generate // 2:
                title = f"Desarrollo inicial - Semana {week}"
                description = f"Avanzar en los fundamentos de {goal.category} según el plan establecido"
            elif week <= weeks_to_generate * 3 // 4:
                title = f"Progreso intermedio - Semana {week}"
                description = f"Consolidar conocimientos y aplicar lo aprendido en {goal.title}"
            else:
                title = f"Finalización - Semana {week}"
                description = f"Completar objetivos finales y prepararse para lograr {goal.title}"
            
            checkpoints.append({
                "title": title,
                "description": description,
                "week_number": week,
                "target_date": target_date.strftime("%Y-%m-%d"),
                "is_completed": False
            })
    
    except Exception as e:
        logging.error(f"Error generating basic checkpoints: {str(e)}")
        # Minimal fallback
        checkpoints = [{
            "title": "Checkpoint inicial",
            "description": f"Comenzar trabajo en {goal.title}",
            "week_number": 1,
            "target_date": datetime.now().strftime("%Y-%m-%d"),
            "is_completed": False
        }]
    
    return checkpoints

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register")
async def register_user(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Create user
    user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role=user_data.role
    )
    
    await db.users.insert_one(user.dict())
    
    # Create token
    token = create_jwt_token(user.dict())
    
    return {
        "message": "Usuario registrado exitosamente",
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }

@api_router.post("/auth/login")
async def login_user(login_data: UserLogin):
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    token = create_jwt_token(user)
    
    return {
        "message": "Login exitoso",
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }

@api_router.get("/auth/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"],
        "profile": current_user.get("profile", {})
    }

# ==================== GOALS ROUTES ====================

@api_router.post("/goals", response_model=dict)
async def create_goal(goal_data: GoalCreate, current_user: dict = Depends(get_current_user)):
    try:
        # Restricción: Los administradores no pueden crear metas
        if current_user["role"] == "admin":
            raise HTTPException(
                status_code=403, 
                detail="Los administradores no pueden crear metas. Su función es gestionar el sistema."
            )
        
        goal = Goal(
            user_id=current_user["id"],
            title=goal_data.title,
            description=goal_data.description,
            category=goal_data.category,
            target_date=goal_data.target_date,
            time_commitment_hours_per_week=goal_data.time_commitment_hours_per_week,
            deadline_months=goal_data.deadline_months,
            metadata=goal_data.metadata
        )
        
        goal_dict = goal.dict()
        await db.goals.insert_one(goal_dict)
        
        # Remove MongoDB _id for response
        if "_id" in goal_dict:
            goal_dict.pop("_id")
        
        logging.info(f"Goal created successfully for user {current_user['id']}: {goal.title}")
        
        return {
            "message": "Meta creada exitosamente",
            "goal": goal_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error creating goal: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creando meta: {str(e)}")

@api_router.get("/goals")
async def get_user_goals(current_user: dict = Depends(get_current_user)):
    try:
        # Restricción: Los administradores no tienen metas propias
        if current_user["role"] == "admin":
            return {"goals": [], "message": "Los administradores no tienen metas personales"}
        
        goals = await db.goals.find({"user_id": current_user["id"]}).to_list(100)
        # Convert ObjectId to string for JSON serialization
        for goal in goals:
            if "_id" in goal:
                goal.pop("_id")  # Remove MongoDB _id field
        return {"goals": goals}
    except Exception as e:
        logging.error(f"Error getting user goals: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo metas: {str(e)}")

@api_router.get("/goals/{goal_id}")
async def get_goal(goal_id: str, current_user: dict = Depends(get_current_user)):
    try:
        goal = await db.goals.find_one({"id": goal_id, "user_id": current_user["id"]})
        if not goal:
            raise HTTPException(status_code=404, detail="Meta no encontrada")
        
        # Remove MongoDB _id field
        if "_id" in goal:
            goal.pop("_id")
        
        return goal
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting goal: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo meta: {str(e)}")

@api_router.put("/goals/{goal_id}/status")
async def update_goal_status(goal_id: str, status: str, current_user: dict = Depends(get_current_user)):
    try:
        # Get the goal to validate
        goal = await db.goals.find_one({"id": goal_id, "user_id": current_user["id"]})
        if not goal:
            raise HTTPException(status_code=404, detail="Meta no encontrada")
        
        # If trying to mark as completed, validate timing and checkpoint completion
        if status == "completed":
            # Calculate actual end date based on start date + deadline months
            if goal.get("target_date") and goal.get("deadline_months"):
                from datetime import datetime
                start_date = datetime.strptime(goal["target_date"], "%Y-%m-%d")
                deadline_date = start_date + timedelta(days=goal["deadline_months"] * 30)  # Aproximadamente
                today = datetime.now()
                
                if today < deadline_date:
                    raise HTTPException(
                        status_code=400, 
                        detail=f"No puedes marcar la meta como completada antes de la fecha límite calculada ({deadline_date.strftime('%Y-%m-%d')}). "
                               f"La meta comenzó el {goal['target_date']} y tiene un plazo de {goal['deadline_months']} meses."
                    )
            
            # Check if all checkpoints are completed
            incomplete_checkpoints = await db.checkpoints.count_documents({
                "goal_id": goal_id,
                "user_id": current_user["id"],
                "is_completed": False
            })
            
            if incomplete_checkpoints > 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Debes completar todos los checkpoints antes de marcar la meta como completada. "
                           f"Tienes {incomplete_checkpoints} checkpoints pendientes."
                )
        
        result = await db.goals.update_one(
            {"id": goal_id, "user_id": current_user["id"]},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Meta no encontrada")
        
        logging.info(f"Goal {goal_id} status updated to {status} by user {current_user['id']}")
        
        return {"message": "Estado actualizado exitosamente"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating goal status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error actualizando estado: {str(e)}")

@api_router.delete("/goals/{goal_id}")
async def delete_goal(goal_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.goals.delete_one({"id": goal_id, "user_id": current_user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    
    return {"message": "Meta eliminada exitosamente"}

# ==================== AI STRATEGY ROUTES ====================

@api_router.post("/goals/{goal_id}/generate-strategy")
async def generate_strategy(goal_id: str, current_user: dict = Depends(get_current_user)):
    try:
        # Restricción: Los administradores no pueden generar estrategias (no tienen metas)
        if current_user["role"] == "admin":
            raise HTTPException(
                status_code=403, 
                detail="Los administradores no pueden generar estrategias ya que no tienen metas."
            )
        
        # Get goal and verify ownership
        goal = await db.goals.find_one({"id": goal_id, "user_id": current_user["id"]})
        if not goal:
            raise HTTPException(status_code=404, detail="Meta no encontrada")
        
        goal_obj = Goal(**goal)
        
        logging.info(f"Generating AI strategy for goal {goal_id} by user {current_user['id']}")
        
        # Generate AI strategy with checkpoints
        strategy_text, checkpoints_data = await generate_ai_strategy(goal_obj, current_user)
        
        # Save strategy
        strategy = AIStrategy(
            goal_id=goal_id,
            user_id=current_user["id"],
            strategy_text=strategy_text,
            checkpoints=checkpoints_data,
            steps=[]
        )
        
        strategy_dict = strategy.dict()
        await db.ai_strategies.insert_one(strategy_dict)
        
        # Remove MongoDB _id for response
        if "_id" in strategy_dict:
            strategy_dict.pop("_id")
        
        # Create individual checkpoint documents for progress tracking
        checkpoint_documents = []
        for checkpoint_data in checkpoints_data:
            checkpoint = Checkpoint(
                goal_id=goal_id,
                user_id=current_user["id"],
                strategy_id=strategy.id,
                title=checkpoint_data["title"],
                description=checkpoint_data["description"],
                week_number=checkpoint_data["week_number"],
                target_date=checkpoint_data["target_date"],
                is_completed=False
            )
            checkpoint_documents.append(checkpoint.dict())
        
        # Save checkpoints to database
        if checkpoint_documents:
            await db.checkpoints.insert_many(checkpoint_documents)
            logging.info(f"Created {len(checkpoint_documents)} checkpoints for goal {goal_id}")
        
        logging.info(f"AI strategy generated successfully for goal {goal_id}")
        
        return {
            "message": "Estrategia generada exitosamente",
            "strategy": strategy_dict,
            "checkpoints_created": len(checkpoint_documents)
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error generating strategy for goal {goal_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generando estrategia: {str(e)}")

@api_router.get("/goals/{goal_id}/strategies")
async def get_goal_strategies(goal_id: str, current_user: dict = Depends(get_current_user)):
    try:
        strategies = await db.ai_strategies.find({
            "goal_id": goal_id, 
            "user_id": current_user["id"]
        }).sort("generated_at", -1).to_list(10)
        
        # Clean MongoDB _id fields
        for strategy in strategies:
            if "_id" in strategy:
                strategy.pop("_id")
        
        return {"strategies": strategies}
    except Exception as e:
        logging.error(f"Error getting strategies for goal {goal_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo estrategias: {str(e)}")

# ==================== CHECKPOINT ROUTES ====================

@api_router.get("/checkpoints")
async def get_user_checkpoints(current_user: dict = Depends(get_current_user)):
    """Obtener el primer checkpoint pendiente de cada meta del usuario"""
    try:
        # Restricción: Los administradores no tienen checkpoints
        if current_user["role"] == "admin":
            return {"checkpoints": [], "message": "Los administradores no tienen checkpoints personales"}
        
        # Get all user goals
        user_goals = await db.goals.find({
            "user_id": current_user["id"],
            "status": {"$in": ["active", "paused"]}  # Solo metas activas o pausadas
        }).to_list(100)
        
        goals_checkpoints = {}
        
        for goal in user_goals:
            if "_id" in goal:
                goal.pop("_id")
            
            goal_id = goal["id"]
            
            # Get the first incomplete checkpoint for this goal
            next_checkpoint = await db.checkpoints.find_one({
                "goal_id": goal_id,
                "user_id": current_user["id"],
                "is_completed": False
            }, sort=[("week_number", 1)])
            
            if next_checkpoint:
                if "_id" in next_checkpoint:
                    next_checkpoint.pop("_id")
                
                # Check if checkpoint is overdue
                from datetime import datetime
                today = datetime.now().strftime("%Y-%m-%d")
                is_overdue = next_checkpoint["target_date"] < today
                next_checkpoint["is_overdue"] = is_overdue
                
                goals_checkpoints[goal_id] = {
                    "goal": goal,
                    "current_checkpoint": next_checkpoint,
                    "total_checkpoints": await db.checkpoints.count_documents({
                        "goal_id": goal_id,
                        "user_id": current_user["id"]
                    }),
                    "completed_checkpoints": await db.checkpoints.count_documents({
                        "goal_id": goal_id,
                        "user_id": current_user["id"],
                        "is_completed": True
                    })
                }
        
        return {"goals_checkpoints": goals_checkpoints}
    except Exception as e:
        logging.error(f"Error getting user checkpoints: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo checkpoints: {str(e)}")

@api_router.get("/goals/{goal_id}/checkpoints")
async def get_goal_checkpoints(goal_id: str, current_user: dict = Depends(get_current_user)):
    """Obtener checkpoints específicos de una meta"""
    try:
        # Verify goal ownership
        goal = await db.goals.find_one({"id": goal_id, "user_id": current_user["id"]})
        if not goal:
            raise HTTPException(status_code=404, detail="Meta no encontrada")
        
        checkpoints = await db.checkpoints.find({
            "goal_id": goal_id,
            "user_id": current_user["id"]
        }).sort("week_number", 1).to_list(100)
        
        # Clean MongoDB _id fields
        for checkpoint in checkpoints:
            if "_id" in checkpoint:
                checkpoint.pop("_id")
        
        return {"checkpoints": checkpoints}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting goal checkpoints: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo checkpoints de la meta: {str(e)}")

@api_router.put("/checkpoints/{checkpoint_id}")
async def update_checkpoint(checkpoint_id: str, update_data: CheckpointUpdate, current_user: dict = Depends(get_current_user)):
    """Actualizar estado de un checkpoint con validaciones secuenciales y de plazo"""
    try:
        # Verify checkpoint ownership
        checkpoint = await db.checkpoints.find_one({"id": checkpoint_id, "user_id": current_user["id"]})
        if not checkpoint:
            raise HTTPException(status_code=404, detail="Checkpoint no encontrado")
        
        # If trying to complete the checkpoint, validate timing first
        if update_data.is_completed and not checkpoint["is_completed"]:
            # Check if trying to complete before target date
            from datetime import datetime as dt
            target_date = dt.strptime(checkpoint["target_date"], "%Y-%m-%d")
            today = dt.now()
            today_date_only = dt.strptime(today.strftime("%Y-%m-%d"), "%Y-%m-%d")
            
            if today_date_only < target_date:
                days_early = (target_date - today_date_only).days
                raise HTTPException(
                    status_code=400,
                    detail=f"No puedes completar este checkpoint antes de su fecha objetivo ({checkpoint['target_date']}). "
                           f"Debes esperar {days_early} día{'s' if days_early != 1 else ''} más para poder marcarlo como completado."
                )
            
            # Get all checkpoints for this goal, ordered by week
            goal_checkpoints = await db.checkpoints.find({
                "goal_id": checkpoint["goal_id"],
                "user_id": current_user["id"]
            }).sort("week_number", 1).to_list(100)
            
            # Find the first incomplete checkpoint
            first_incomplete = None
            for cp in goal_checkpoints:
                if not cp["is_completed"]:
                    first_incomplete = cp
                    break
            
            # Validate this is the next checkpoint in sequence
            if first_incomplete and first_incomplete["id"] != checkpoint_id:
                raise HTTPException(
                    status_code=400, 
                    detail="Debes completar los checkpoints en orden secuencial. Completa primero el checkpoint anterior."
                )
        
        # Prepare update data
        update_fields = {
            "is_completed": update_data.is_completed
        }
        
        if update_data.is_completed:
            completion_date = datetime.utcnow()
            update_fields["completed_at"] = completion_date
            
            # Check if completed after target date (late completion)
            from datetime import datetime as dt
            target_date = dt.strptime(checkpoint["target_date"], "%Y-%m-%d")
            completion_date_only = dt.strptime(completion_date.strftime("%Y-%m-%d"), "%Y-%m-%d")
            
            is_late = completion_date_only > target_date
            update_fields["completed_late"] = is_late
            
            if is_late:
                days_late = (completion_date_only - target_date).days
                update_fields["days_late"] = days_late
        else:
            update_fields["completed_at"] = None
            update_fields["completed_late"] = False
            update_fields["days_late"] = 0
        
        # Update checkpoint
        result = await db.checkpoints.update_one(
            {"id": checkpoint_id, "user_id": current_user["id"]},
            {"$set": update_fields}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Checkpoint no encontrado")
        
        logging.info(f"Checkpoint {checkpoint_id} updated by user {current_user['id']}: completed={update_data.is_completed}")
        
        response_data = {
            "message": "Checkpoint actualizado exitosamente",
            "is_completed": update_data.is_completed
        }
        
        if update_data.is_completed and update_fields.get("completed_late"):
            response_data["warning"] = f"Checkpoint completado {update_fields.get('days_late', 0)} días después del plazo previsto"
        
        return response_data
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating checkpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error actualizando checkpoint: {str(e)}")

@api_router.get("/progress/stats")
async def get_progress_stats(current_user: dict = Depends(get_current_user)):
    """Obtener estadísticas de progreso del usuario"""
    try:
        # Restricción: Los administradores no tienen estadísticas de progreso
        if current_user["role"] == "admin":
            return {"message": "Los administradores no tienen estadísticas de progreso personales"}
        
        # Get all user checkpoints
        total_checkpoints = await db.checkpoints.count_documents({"user_id": current_user["id"]})
        completed_checkpoints = await db.checkpoints.count_documents({
            "user_id": current_user["id"],
            "is_completed": True
        })
        
        # Get overdue checkpoints (past target date and not completed)
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        overdue_checkpoints = await db.checkpoints.count_documents({
            "user_id": current_user["id"],
            "is_completed": False,
            "target_date": {"$lt": today}
        })
        
        # Calculate completion rate
        completion_rate = (completed_checkpoints / total_checkpoints * 100) if total_checkpoints > 0 else 0
        
        return {
            "total_checkpoints": total_checkpoints,
            "completed_checkpoints": completed_checkpoints,
            "pending_checkpoints": total_checkpoints - completed_checkpoints,
            "overdue_checkpoints": overdue_checkpoints,
            "completion_rate": round(completion_rate, 2)
        }
    except Exception as e:
        logging.error(f"Error getting progress stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo estadísticas: {str(e)}")

# ==================== PROGRESS ROUTES ====================

@api_router.post("/progress")
async def create_progress_entry(progress_data: ProgressCreate, current_user: dict = Depends(get_current_user)):
    # Verify goal belongs to user
    goal = await db.goals.find_one({"id": progress_data.goal_id, "user_id": current_user["id"]})
    if not goal:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    
    progress = ProgressEntry(
        goal_id=progress_data.goal_id,
        user_id=current_user["id"],
        date=datetime.utcnow().strftime("%Y-%m-%d"),
        progress_percentage=progress_data.progress_percentage,
        notes=progress_data.notes,
        metrics=progress_data.metrics,
        mood=progress_data.mood
    )
    
    await db.progress_entries.insert_one(progress.dict())
    
    return {
        "message": "Progreso registrado exitosamente",
        "progress": progress.dict()
    }

@api_router.get("/goals/{goal_id}/progress")
async def get_goal_progress(goal_id: str, current_user: dict = Depends(get_current_user)):
    progress_entries = await db.progress_entries.find({
        "goal_id": goal_id, 
        "user_id": current_user["id"]
    }).sort("date", -1).to_list(50)
    
    return {"progress": progress_entries}

# ==================== DATABASE VIEWER ROUTES (ADMIN ONLY) ====================

@api_router.get("/admin/database/collections")
async def get_database_collections(current_user: dict = Depends(get_current_user)):
    """Admin: Ver todas las colecciones de la base de datos"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado. Solo administradores.")
    
    collections = await db.list_collection_names()
    result = {}
    
    for collection_name in collections:
        count = await db[collection_name].count_documents({})
        result[collection_name] = {
            "count": count,
            "name": collection_name
        }
    
    return {"collections": result}

@api_router.get("/admin/database/collection/{collection_name}")
async def get_collection_data(collection_name: str, limit: int = 50, current_user: dict = Depends(get_current_user)):
    """Admin: Ver datos de una colección específica"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado. Solo administradores.")
    
    # Validar que la colección existe
    collections = await db.list_collection_names()
    if collection_name not in collections:
        raise HTTPException(status_code=404, detail="Colección no encontrada")
    
    cursor = db[collection_name].find({}).limit(limit)
    documents = []
    
    async for doc in cursor:
        if '_id' in doc:
            del doc['_id']
        documents.append(doc)
    
    return {
        "collection": collection_name,
        "documents": documents,
        "count": len(documents)
    }

@api_router.get("/admin/database/export")
async def export_database_files(current_user: dict = Depends(get_current_user)):
    """Admin: Exportar todos los datos para Atlas"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado. Solo administradores.")
    
    import os
    import zipfile
    from fastapi.responses import FileResponse
    import tempfile
    
    # Crear ZIP con todos los archivos
    zip_path = "/tmp/dailypath_atlas_export.zip"
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        atlas_dir = "/app/atlas_import"
        if os.path.exists(atlas_dir):
            for filename in os.listdir(atlas_dir):
                file_path = os.path.join(atlas_dir, filename)
                if os.path.isfile(file_path):
                    zipf.write(file_path, filename)
    
    return FileResponse(
        path=zip_path,
        filename="dailypath_atlas_import.zip",
        media_type="application/zip"
    )

@api_router.get("/admin/database/collection/{collection_name}/sample")
async def get_collection_sample(collection_name: str, current_user: dict = Depends(get_current_user)):
    """Admin: Ver un documento de ejemplo de una colección"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado. Solo administradores.")
    
    # Validar que la colección existe
    collections = await db.list_collection_names()
    if collection_name not in collections:
        raise HTTPException(status_code=404, detail="Colección no encontrada")
    
    doc = await db[collection_name].find_one({})
    if doc and '_id' in doc:
        del doc['_id']
    
    return {
        "collection": collection_name,
        "sample": doc or {},
        "fields": list(doc.keys()) if doc else []
    }

# ==================== SUPPORT SYSTEM ROUTES ====================

@api_router.post("/support/tickets")
async def create_support_ticket(ticket_data: SupportTicketCreate, current_user: dict = Depends(get_current_user)):
    """Solo usuarios (no admins) pueden crear tickets de soporte"""
    try:
        # Verificar que el usuario NO sea admin
        if current_user.get("role") == "admin":
            raise HTTPException(
                status_code=403, 
                detail="Los administradores no pueden crear tickets de soporte. Use el panel de administración directamente."
            )
        
        ticket = SupportTicket(
            user_id=current_user["id"],
            user_name=current_user["name"],
            user_email=current_user["email"],
            subject=ticket_data.subject,
            message=ticket_data.message,
            category=ticket_data.category,
            priority=ticket_data.priority
        )
        
        ticket_dict = ticket.dict()
        await db.support_tickets.insert_one(ticket_dict)
        
        # Remove MongoDB _id for response
        if "_id" in ticket_dict:
            ticket_dict.pop("_id")
        
        logging.info(f"Support ticket created by user {current_user['id']}: {ticket.subject}")
        
        return {
            "message": "Ticket de soporte creado exitosamente",
            "ticket": ticket_dict
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error creating support ticket: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creando ticket: {str(e)}")

@api_router.get("/support/tickets")
async def get_user_tickets(current_user: dict = Depends(get_current_user)):
    """Usuario obtiene sus tickets"""
    try:
        tickets = await db.support_tickets.find({"user_id": current_user["id"]}).sort("created_at", -1).to_list(50)
        # Remove MongoDB _id fields
        for ticket in tickets:
            if "_id" in ticket:
                ticket.pop("_id")
        return {"tickets": tickets}
    except Exception as e:
        logging.error(f"Error getting user tickets: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo tickets: {str(e)}")

@api_router.get("/admin/support/tickets")
async def get_all_tickets(current_user: dict = Depends(get_current_user)):
    """Admin obtiene todos los tickets"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    try:
        tickets = await db.support_tickets.find({}).sort("created_at", -1).to_list(100)
        # Remove MongoDB _id fields
        for ticket in tickets:
            if "_id" in ticket:
                ticket.pop("_id")
        return {"tickets": tickets}
    except Exception as e:
        logging.error(f"Error getting all tickets: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo tickets: {str(e)}")

@api_router.put("/admin/support/tickets/{ticket_id}")
async def respond_to_ticket(ticket_id: str, response_data: AdminResponse, current_user: dict = Depends(get_current_user)):
    """Admin responde a un ticket"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    try:
        update_data = {
            "admin_response": response_data.admin_response,
            "status": response_data.status,
            "updated_at": datetime.utcnow()
        }
        
        if response_data.status == "resolved":
            update_data["resolved_at"] = datetime.utcnow()
        
        result = await db.support_tickets.update_one(
            {"id": ticket_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Ticket no encontrado")
        
        logging.info(f"Admin {current_user['id']} responded to ticket {ticket_id}")
        
        return {"message": "Respuesta enviada exitosamente"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error responding to ticket: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error respondiendo ticket: {str(e)}")

# ==================== ADVANCED ADMIN ROUTES ====================

@api_router.get("/admin/goals")
async def get_all_goals(current_user: dict = Depends(get_current_user)):
    """Admin obtiene todas las metas del sistema"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    try:
        goals = await db.goals.find({}).sort("created_at", -1).to_list(200)
        
        # Enrich goals with user information
        enriched_goals = []
        for goal in goals:
            if "_id" in goal:
                goal.pop("_id")
            
            # Get user info
            user = await db.users.find_one({"id": goal.get("user_id")}, {"password_hash": 0})
            if user:
                goal["user_name"] = user.get("name", "Usuario desconocido")
                goal["user_email"] = user.get("email", "")
            else:
                goal["user_name"] = "Usuario eliminado"
                goal["user_email"] = ""
            
            enriched_goals.append(goal)
        
        return {"goals": enriched_goals}
    except Exception as e:
        logging.error(f"Error getting all goals: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo todas las metas: {str(e)}")

@api_router.get("/admin/users")
async def get_all_users(current_user: dict = Depends(get_current_user)):
    """Admin obtiene todos los usuarios"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    try:
        users = await db.users.find({}, {"password_hash": 0}).sort("created_at", -1).to_list(100)
        
        # Add goal count for each user
        enriched_users = []
        for user in users:
            if "_id" in user:
                user.pop("_id")
            
            # Count user's goals
            user_goals = await db.goals.count_documents({"user_id": user["id"]})
            active_goals = await db.goals.count_documents({"user_id": user["id"], "status": "active"})
            completed_goals = await db.goals.count_documents({"user_id": user["id"], "status": "completed"})
            
            user["goal_stats"] = {
                "total_goals": user_goals,
                "active_goals": active_goals,
                "completed_goals": completed_goals,
                "success_rate": (completed_goals / user_goals * 100) if user_goals > 0 else 0
            }
            
            enriched_users.append(user)
        
        return {"users": enriched_users}
    except Exception as e:
        logging.error(f"Error getting all users: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo usuarios: {str(e)}")

@api_router.get("/admin/stats")
async def get_advanced_admin_stats(current_user: dict = Depends(get_current_user)):
    """Estadísticas administrativas avanzadas con promedios ponderados"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    try:
        # Estadísticas básicas
        total_users = await db.users.count_documents({})
        total_goals = await db.goals.count_documents({})
        active_goals = await db.goals.count_documents({"status": "active"})
        completed_goals = await db.goals.count_documents({"status": "completed"})
        paused_goals = await db.goals.count_documents({"status": "paused"})
        abandoned_goals = await db.goals.count_documents({"status": "abandoned"})
        
        # Obtener todas las metas para análisis ponderado
        all_goals = await db.goals.find({}).to_list(1000)
        
        # Calcular promedio ponderado de éxito
        if not all_goals:
            weighted_success_rate = 0
            category_stats = {}
            difficulty_stats = {}
        else:
            # Factores de peso para el cálculo ponderado
            def calculate_goal_weight(goal):
                base_weight = 1.0
                
                # Peso por dificultad (metas más difíciles valen más)
                difficulty = goal.get('metadata', {}).get('difficulty', 'media')
                difficulty_weights = {'facil': 0.8, 'media': 1.0, 'dificil': 1.3}
                base_weight *= difficulty_weights.get(difficulty, 1.0)
                
                # Peso por tiempo comprometido (más horas = más peso)
                hours_per_week = goal.get('time_commitment_hours_per_week', 5)
                if hours_per_week >= 10:
                    base_weight *= 1.2
                elif hours_per_week >= 20:
                    base_weight *= 1.5
                
                # Peso por duración de la meta (metas a largo plazo valen más)
                deadline_months = goal.get('deadline_months', 6)
                if deadline_months >= 12:
                    base_weight *= 1.1
                
                return base_weight
            
            total_weighted_score = 0
            total_weight = 0
            category_data = {}
            difficulty_data = {}
            
            for goal in all_goals:
                weight = calculate_goal_weight(goal)
                total_weight += weight
                
                # Calcular score de éxito (completed=1, active=0.5, paused=0.2, abandoned=0)
                status = goal.get('status', 'active')
                status_scores = {
                    'completed': 1.0,
                    'active': 0.5,      # Parcial por estar en progreso
                    'paused': 0.2,      # Menor por estar pausada
                    'abandoned': 0.0    # Sin éxito
                }
                score = status_scores.get(status, 0.5)
                total_weighted_score += score * weight
                
                # Estadísticas por categoría
                category = goal.get('category', 'personal')
                if category not in category_data:
                    category_data[category] = {'total': 0, 'completed': 0, 'weight': 0}
                category_data[category]['total'] += 1
                category_data[category]['weight'] += weight
                if status == 'completed':
                    category_data[category]['completed'] += 1
                
                # Estadísticas por dificultad
                difficulty = goal.get('metadata', {}).get('difficulty', 'media')
                if difficulty not in difficulty_data:
                    difficulty_data[difficulty] = {'total': 0, 'completed': 0, 'weight': 0}
                difficulty_data[difficulty]['total'] += 1
                difficulty_data[difficulty]['weight'] += weight
                if status == 'completed':
                    difficulty_data[difficulty]['completed'] += 1
            
            # Calcular promedio ponderado
            weighted_success_rate = (total_weighted_score / total_weight * 100) if total_weight > 0 else 0
            
            # Procesar estadísticas por categoría
            category_stats = {}
            for cat, data in category_data.items():
                category_stats[cat] = {
                    'total_goals': data['total'],
                    'completed_goals': data['completed'],
                    'success_rate': (data['completed'] / data['total'] * 100) if data['total'] > 0 else 0,
                    'avg_weight': data['weight'] / data['total'] if data['total'] > 0 else 0
                }
            
            # Procesar estadísticas por dificultad
            difficulty_stats = {}
            for diff, data in difficulty_data.items():
                difficulty_stats[diff] = {
                    'total_goals': data['total'],
                    'completed_goals': data['completed'],
                    'success_rate': (data['completed'] / data['total'] * 100) if data['total'] > 0 else 0,
                    'avg_weight': data['weight'] / data['total'] if data['total'] > 0 else 0
                }
        
        # Estadísticas de soporte
        total_tickets = await db.support_tickets.count_documents({})
        open_tickets = await db.support_tickets.count_documents({"status": "open"})
        resolved_tickets = await db.support_tickets.count_documents({"status": "resolved"})
        
        # Estadísticas de actividad reciente (últimos 30 días)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_users = await db.users.count_documents({"created_at": {"$gte": thirty_days_ago}})
        recent_goals = await db.goals.count_documents({"created_at": {"$gte": thirty_days_ago}})
        
        return {
            "basic_stats": {
                "total_users": total_users,
                "total_goals": total_goals,
                "active_goals": active_goals,
                "completed_goals": completed_goals,
                "paused_goals": paused_goals,
                "abandoned_goals": abandoned_goals,
                "simple_success_rate": (completed_goals / total_goals * 100) if total_goals > 0 else 0
            },
            "advanced_metrics": {
                "weighted_success_rate": round(weighted_success_rate, 2),
                "category_breakdown": category_stats,
                "difficulty_breakdown": difficulty_stats
            },
            "support_stats": {
                "total_tickets": total_tickets,
                "open_tickets": open_tickets,
                "resolved_tickets": resolved_tickets,
                "resolution_rate": (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0
            },
            "recent_activity": {
                "new_users_30d": recent_users,
                "new_goals_30d": recent_goals
            }
        }
    except Exception as e:
        logging.error(f"Error getting admin stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo estadísticas: {str(e)}")

# ==================== BASIC ADMIN ROUTES (LEGACY) ====================

# ==================== BASIC ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "DailyPath API - Aplicación de gestión de metas personalizadas"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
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