import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import { Card, CardHeader, CardTitle, CardContent } from './components/ui/card';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Textarea } from './components/ui/textarea';
import { Badge } from './components/ui/badge';
import { Progress } from './components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { PlusCircle, Target, Brain, TrendingUp, LogOut, User, BarChart3, Settings, Trophy, Calendar, CheckCircle2, MessageSquare, Users, AlertCircle, Activity, PieChart, Clock } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Funciones de traducción
const translateCategory = (category) => {
  const translations = {
    // Valores en español
    'salud': 'Salud',
    'carrera': 'Carrera', 
    'finanzas': 'Finanzas',
    'educacion': 'Educación',
    'personal': 'Personal',
    'negocios': 'Negocios',
    // Valores en inglés (para compatibilidad con datos existentes)
    'health': 'Salud',
    'career': 'Carrera',
    'finance': 'Finanzas',
    'education': 'Educación',
    'business': 'Negocios'
  };
  return translations[category?.toLowerCase()] || category;
};

const translateStatus = (status) => {
  const translations = {
    // Valores en español
    'activo': 'Activo',
    'completado': 'Completado',
    'pausado': 'Pausado',
    'abandonado': 'Abandonado',
    'abierto': 'Abierto',
    'cerrado': 'Cerrado', 
    'resuelto': 'Resuelto',
    'en_proceso': 'En Proceso',
    // Valores en inglés (para compatibilidad)
    'active': 'Activo',
    'completed': 'Completado',
    'paused': 'Pausado',
    'abandoned': 'Abandonado',
    'open': 'Abierto',
    'closed': 'Cerrado',
    'resolved': 'Resuelto',
    'in_progress': 'En Proceso'
  };
  return translations[status?.toLowerCase()] || status;
};

const translatePriority = (priority) => {
  const translations = {
    // Valores en español
    'baja': 'Baja',
    'media': 'Media',
    'alta': 'Alta',
    'urgente': 'Urgente',
    // Valores en inglés (para compatibilidad)
    'low': 'Baja',
    'medium': 'Media',
    'high': 'Alta',
    'urgent': 'Urgente'
  };
  return translations[priority?.toLowerCase()] || priority;
};

const translateDifficulty = (difficulty) => {
  const translations = {
    // Valores en español
    'facil': 'Fácil',
    'media': 'Media',
    'dificil': 'Difícil',
    // Valores en inglés (para compatibilidad)
    'easy': 'Fácil',
    'medium': 'Media',
    'hard': 'Difícil',
    // Eliminar duplicados - normalizar variaciones
    'medio': 'Media'
  };
  return translations[difficulty?.toLowerCase()] || difficulty;
};

// Componente de Logo Personalizado
const DailyPathLogo = ({ size = "w-8 h-8", className = "" }) => {
  return (
    <img 
      src="https://customer-assets.emergentagent.com/job_dailypath-app/artifacts/goj1eryo_upscalemedia-transformed.png"
      alt="DailyPath Logo"
      className={`${size} ${className}`}
      style={{ objectFit: 'contain' }}
    />
  );
};

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [Metas, setMetas] = useState([]);
  const [loading, setLoading] = useState(false);
  const [ActivoTab, setActivoTab] = useState('dashboard');

  // Admin-specific state
  const [adminStats, setAdminStats] = useState(null);
  const [allUsers, setAllUsers] = useState([]);
  const [tickets, setTickets] = useState([]);

  // Support system state
  const [userTickets, setUserTickets] = useState([]);
  const [newTicket, setNewTicket] = useState({
    subject: '',
    message: '',
    category: 'General',
    priority: 'media'
  });

  // Goal detail state
  const [selectedGoal, setSelectedGoal] = useState(null);
  const [goalStrategies, setGoalStrategies] = useState([]);
  const [showGoalDetail, setShowGoalDetail] = useState(false);

  // Checkpoints and progress state
  const [userCheckpoints, setUserCheckpoints] = useState({});
  const [progressStats, setProgressStats] = useState(null);
  const [loadingCheckpoint, setLoadingCheckpoint] = useState(false);

  // Auth forms state
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({
    name: '',
    email: '',
    password: '',
    role: 'user'
  });

  // Goal creation state
  const [newGoal, setNewGoal] = useState({
    title: '',
    description: '',
    category: 'personal',
    target_date: '',
    time_commitment_hours_per_week: 5,
    deadline_months: 6,
    metadata: {
      difficulty: 'media',
      resources_available: [],
      obstacles: []
    }
  });

  // Progress tracking state
  const [progressForm, setProgressForm] = useState({
    goal_id: '',
    progress_percentage: 0,
    notes: '',
    metrics: {},
    mood: 'neutral'
  });

  useEffect(() => {
    if (token) {
      getCurrentUser();
      // Solo cargar metas y tickets para usuarios normales
      if (user && user.role !== 'admin') {
        getUserMetas();
        getUserTickets();
      }
    }
  }, [token]);

  useEffect(() => {
    if (user) {
      if (user.role === 'admin') {
        getAdminStats();
        getAllTickets();
        getAllUsers();
      } else {
        getUserMetas();
        getUserTickets();
        getUserCheckpoints();
        getProgressStats();
      }
    }
  }, [user]);

  const getCurrentUser = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUser(response.data);
    } catch (error) {
      console.error('Error getting user:', error);
      logout();
    }
  };

  const getUserMetas = async () => {
    try {
      const response = await axios.get(`${API}/Metas`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setMetas(response.data.Metas);
    } catch (error) {
      console.error('Error getting Metas:', error);
    }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const endpoint = authMode === 'login' ? '/auth/login' : '/auth/register';
      const response = await axios.post(`${API}${endpoint}`, authForm);
      
      const { token: newToken, user: userData } = response.data;
      localStorage.setItem('token', newToken);
      setToken(newToken);
      setUser(userData);
      
      // Reset form
      setAuthForm({ name: '', email: '', password: '', role: 'user' });
    } catch (error) {
      alert(error.response?.data?.detail || 'Error en autenticación');
    }
    
    setLoading(false);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setMetas([]);
  };

  const createGoal = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${API}/Metas`, newGoal, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      // Reset form and refresh Metas
      setNewGoal({
        title: '',
        description: '',
        category: 'personal',
        target_date: '',
        time_commitment_hours_per_week: 5,
        deadline_months: 6,
        metadata: { difficulty: 'media', resources_available: [], obstacles: [] }
      });
      
      getUserMetas();
      alert('¡Meta creada exitosamente!');
    } catch (error) {
      alert(error.response?.data?.detail || 'Error creando meta');
    }
    
    setLoading(false);
  };

  // Función para calcular fecha de finalización esperada
  const calculateEndDate = (startDate, deadlineMonths) => {
    if (!startDate || !deadlineMonths) return 'No calculado';
    
    const start = new Date(startDate);
    const end = new Date(start);
    end.setMonth(end.getMonth() + deadlineMonths);
    
    return end.toLocaleDateString('es-ES', {
      year: 'numeric',
      month: 'long', 
      day: 'numeric'
    });
  };

  const updateGoalStatus = async (goalId, status) => {
    try {
      await axios.put(`${API}/Metas/${goalId}/status?status=${status}`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      getUserMetas();
      if (status === 'completado') {
        alert('🎉 ¡Meta completada exitosamente! Felicidades por tu logro.');
      } else {
        alert('Estado actualizado exitosamente');
      }
    } catch (error) {
      if (error.response?.status === 400) {
        alert(`❌ ${error.response.data.detail}`);
      } else {
        alert('Error actualizando estado');
      }
    }
  };

  const addProgress = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${API}/progress`, progressForm, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setProgressForm({
        goal_id: '',
        progress_percentage: 0,
        notes: '',
        metrics: {},
        mood: 'neutral'
      });
      
      alert('¡Progreso registrado!');
    } catch (error) {
      alert(error.response?.data?.detail || 'Error registrando progreso');
    }
    
    setLoading(false);
  };

  // Support System Functions
  const getUserTickets = async () => {
    try {
      const response = await axios.get(`${API}/support/tickets`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUserTickets(response.data.tickets || []);
    } catch (error) {
      console.error('Error getting user tickets:', error);
    }
  };

  const createSupportTicket = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${API}/support/tickets`, newTicket, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setNewTicket({
        subject: '',
        message: '',
        category: 'General',
        priority: 'media'
      });
      
      getUserTickets();
      alert('¡Ticket de soporte creado exitosamente!');
    } catch (error) {
      alert(error.response?.data?.detail || 'Error creando ticket');
    }
    
    setLoading(false);
  };

  // Admin Functions
  const getAdminStats = async () => {
    try {
      const response = await axios.get(`${API}/admin/stats`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAdminStats(response.data);
    } catch (error) {
      console.error('Error getting admin stats:', error);
    }
  };

  const getAllTickets = async () => {
    try {
      const response = await axios.get(`${API}/admin/support/tickets`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setTickets(response.data.tickets || []);
    } catch (error) {
      console.error('Error getting all tickets:', error);
    }
  };

  const respondToTicket = async (ticketId, adminResponse, status = 'resuelto') => {
    setLoading(true);
    
    try {
      await axios.put(`${API}/admin/support/tickets/${ticketId}`, {
        admin_response: adminResponse,
        status: status
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      getAllTickets();
      alert('Respuesta enviada exitosamente');
    } catch (error) {
      alert(error.response?.data?.detail || 'Error enviando respuesta');
    }
    
    setLoading(false);
  };

  const getAllUsers = async () => {
    try {
      const response = await axios.get(`${API}/admin/users`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAllUsers(response.data.users || []);
    } catch (error) {
      console.error('Error getting all users:', error);
    }
  };

  // Goal detail functions
  const AbiertoGoalDetail = async (goal) => {
    setSelectedGoal(goal);
    await getGoalStrategies(goal.id);
    setShowGoalDetail(true);
  };

  const closeGoalDetail = () => {
    setSelectedGoal(null);
    setGoalStrategies([]);
    setShowGoalDetail(false);
  };

  const getGoalStrategies = async (goalId) => {
    try {
      const response = await axios.get(`${API}/Metas/${goalId}/strategies`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setGoalStrategies(response.data.strategies || []);
    } catch (error) {
      console.error('Error getting goal strategies:', error);
      setGoalStrategies([]);
    }
  };

  const generateStrategyForGoal = async (goalId) => {
    setLoading(true);
    
    try {
      const response = await axios.post(`${API}/Metas/${goalId}/generate-strategy`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      // Refresh strategies for this goal
      await getGoalStrategies(goalId);
      // Refresh checkpoints as they are created with strategies
      await getUserCheckpoints();
      alert(`¡Estrategia generada exitosamente! Se crearon ${response.data.checkpoints_created} checkpoints para seguimiento.`);
    } catch (error) {
      alert(error.response?.data?.detail || 'Error generando estrategia');
    }
    
    setLoading(false);
  };

  // Checkpoint functions
  const getUserCheckpoints = async () => {
    try {
      const response = await axios.get(`${API}/checkpoints`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUserCheckpoints(response.data.Metas_checkpoints || {});
    } catch (error) {
      console.error('Error getting user checkpoints:', error);
    }
  };

  const getProgressStats = async () => {
    try {
      const response = await axios.get(`${API}/progress/stats`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setProgressStats(response.data);
    } catch (error) {
      console.error('Error getting progress stats:', error);
    }
  };

  const updateCheckpoint = async (checkpointId, isCompletado) => {
    setLoadingCheckpoint(true);
    
    try {
      const response = await axios.put(`${API}/checkpoints/${checkpointId}`, {
        is_Completado: isCompletado,
        notes: ""
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      // Show warning if checkpoint Completado late
      if (response.data.warning) {
        alert(`✅ Checkpoint completado!\n⚠️ ${response.data.warning}`);
      } else if (isCompletado) {
        alert('✅ ¡Checkpoint completado a tiempo! Excelente progreso.');
      }
      
      // Refresh checkpoints and stats
      await getUserCheckpoints();
      await getProgressStats();
    } catch (error) {
      if (error.response?.status === 400) {
        alert(`❌ ${error.response.data.detail}`);
      } else {
        alert(error.response?.data?.detail || 'Error actualizando checkpoint');
      }
    }
    
    setLoadingCheckpoint(false);
  };

  // Login/Register Form
  if (!token) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <Card className="w-full max-w-md glassmorphism border-slate-600">
          <CardHeader className="text-center">
            <div className="mx-auto w-16 h-16 rounded-full flex items-center justify-center mb-4">
              <DailyPathLogo size="w-16 h-16" />
            </div>
            <CardTitle className="text-2xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
              DailyPath
            </CardTitle>
            <p className="text-slate-400">Tu asistente inteligente para el logro de metas</p>
          </CardHeader>
          
          <CardContent>
            <div className="flex mb-6 bg-slate-800 rounded-lg p-1">
              <button
                onClick={() => setAuthMode('login')}
                className={`flex-1 py-2 px-4 rounded text-sm font-Media transition ${
                  authMode === 'login' 
                    ? 'bg-purple-600 text-white' 
                    : 'text-slate-300 hover:text-white'
                }`}
              >
                Iniciar Sesión
              </button>
              <button
                onClick={() => setAuthMode('register')}
                className={`flex-1 py-2 px-4 rounded text-sm font-Media transition ${
                  authMode === 'register' 
                    ? 'bg-purple-600 text-white' 
                    : 'text-slate-300 hover:text-white'
                }`}
              >
                Registrarse
              </button>
            </div>

            <form onSubmit={handleAuth} className="space-y-4">
              {authMode === 'register' && (
                <Input
                  placeholder="Nombre completo"
                  value={authForm.name}
                  onChange={(e) => setAuthForm({...authForm, name: e.target.value})}
                  required
                  className="bg-slate-800 border-slate-600 text-white placeholder-slate-400"
                />
              )}
              
              <Input
                type="email"
                placeholder="Email"
                value={authForm.email}
                onChange={(e) => setAuthForm({...authForm, email: e.target.value})}
                required
                className="bg-slate-800 border-slate-600 text-white placeholder-slate-400"
              />
              
              <Input
                type="password"
                placeholder="Contraseña"
                value={authForm.password}
                onChange={(e) => setAuthForm({...authForm, password: e.target.value})}
                required
                className="bg-slate-800 border-slate-600 text-white placeholder-slate-400"
              />

              {authMode === 'register' && (
                <Select value={authForm.role} onValueChange={(value) => setAuthForm({...authForm, role: value})}>
                  <SelectTrigger className="bg-slate-800 border-slate-600 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="user">Usuario</SelectItem>
                    <SelectItem value="admin">Administrador</SelectItem>
                  </SelectContent>
                </Select>
              )}
              
              <Button 
                type="submit" 
                disabled={loading}
                className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
              >
                {loading ? 'Cargando...' : (authMode === 'login' ? 'Iniciar Sesión' : 'Crear Cuenta')}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Main App Dashboard
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-900 to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-700 glassmorphism sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-full flex items-center justify-center">
                <DailyPathLogo size="w-10 h-10" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">DailyPath</h1>
                <p className="text-sm text-slate-400">¡Hola, {user?.name}!</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <Badge variant="outline" className="border-purple-500 text-purple-400">
                {user?.role === 'admin' ? 'Administrador' : 'Usuario'}
              </Badge>
              <Button onClick={logout} variant="outline" size="sm" className="border-slate-600 text-slate-300">
                <LogOut className="w-4 h-4 mr-2" />
                Salir
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={ActivoTab} onValueChange={setActivoTab} className="space-y-6">
          {user?.role === 'admin' ? (
            // ADMIN PANEL
            <>
              <div className="flex justify-center mb-8">
                <TabsList className="grid grid-cols-3 bg-slate-800 border-slate-600 rounded-lg p-1 max-w-xl w-full">
                  <TabsTrigger value="dashboard" className="data-[state=Activo]:bg-purple-600">
                    <BarChart3 className="w-4 h-4 mr-2" />
                    Analíticas
                  </TabsTrigger>
                  <TabsTrigger value="users" className="data-[state=Activo]:bg-purple-600">
                    <Users className="w-4 h-4 mr-2" />
                    Usuarios
                  </TabsTrigger>
                  <TabsTrigger value="support" className="data-[state=Activo]:bg-purple-600">
                    <MessageSquare className="w-4 h-4 mr-2" />
                    Soporte
                  </TabsTrigger>
                </TabsList>
              </div>

              {/* ADMIN DASHBOARD */}
              <TabsContent value="dashboard" className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Promedio Ponderado de Éxito</p>
                          <p className="text-3xl font-bold text-green-400">
                            {adminStats?.advanced_metrics?.weighted_success_rate || 0}%
                          </p>
                        </div>
                        <PieChart className="w-8 h-8 text-green-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Total Usuarios</p>
                          <p className="text-3xl font-bold text-white">
                            {adminStats?.basic_stats?.total_users || 0}
                          </p>
                        </div>
                        <Users className="w-8 h-8 text-blue-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Tickets Abiertos</p>
                          <p className="text-3xl font-bold text-orange-400">
                            {adminStats?.support_stats?.Abierto_tickets || 0}
                          </p>
                        </div>
                        <AlertCircle className="w-8 h-8 text-orange-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Actividad 30d</p>
                          <p className="text-3xl font-bold text-purple-400">
                            {adminStats?.recent_activity?.new_Metas_30d || 0}
                          </p>
                        </div>
                        <Activity className="w-8 h-8 text-purple-400" />
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* Advanced Analytics */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <Card className="glassmorphism border-slate-600">
                    <CardHeader>
                      <CardTitle className="text-white">Análisis por Categoría</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        {adminStats?.advanced_metrics?.category_breakdown && Object.entries(adminStats.advanced_metrics.category_breakdown).map(([category, stats]) => (
                          <div key={category} className="space-y-2">
                            <div className="flex justify-between text-sm">
                              <span className="text-slate-300 capitalize">{translateCategory(category)}</span>
                              <span className="text-white">{stats.success_rate.toFixed(1)}%</span>
                            </div>
                            <Progress value={stats.success_rate} className="h-2" />
                            <div className="flex justify-between text-xs text-slate-400">
                              <span>{stats.Completado_Metas}/{stats.total_Metas} completadas</span>
                              <span>Peso: {stats.avg_weight.toFixed(1)}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardHeader>
                      <CardTitle className="text-white">Análisis por Dificultad</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        {adminStats?.advanced_metrics?.difficulty_breakdown && Object.entries(adminStats.advanced_metrics.difficulty_breakdown).map(([difficulty, stats]) => (
                          <div key={difficulty} className="space-y-2">
                            <div className="flex justify-between text-sm">
                              <span className="text-slate-300 capitalize">{translateDifficulty(difficulty)}</span>
                              <span className="text-white">{stats.success_rate.toFixed(1)}%</span>
                            </div>
                            <Progress value={stats.success_rate} className="h-2" />
                            <div className="flex justify-between text-xs text-slate-400">
                              <span>{stats.Completado_Metas}/{stats.total_Metas} completadas</span>
                              <span>Peso: {stats.avg_weight.toFixed(1)}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              {/* ADMIN SUPPORT TAB */}
              <TabsContent value="support" className="space-y-6">
                  <Card className="glassmorphism border-slate-600">
                  <CardHeader>
                    <CardTitle className="text-white flex items-center">
                      <MessageSquare className="w-5 h-5 mr-2" />
                      Tickets de Soporte
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {tickets.map((ticket) => (
                        <Card key={ticket.id} className="bg-slate-800/50 border-slate-600">
                          <CardContent className="p-4">
                            <div className="flex justify-between items-start mb-3">
                              <div>
                                <h4 className="font-Media text-white">{ticket.subject}</h4>
                                <p className="text-sm text-slate-400">
                                  {ticket.user_name} ({ticket.user_email})
                                </p>
                              </div>
                              <div className="flex items-center space-x-2">
                                <Badge variant={ticket.priority === 'Urgentee' ? 'destructive' : 'secondary'}>
                                  {ticket.priority === 'baja' ? 'Baja' :
                                   ticket.priority === 'media' ? 'Media' :
                                   ticket.priority === 'alta' ? 'Alta' : 'Urgentee'}
                                </Badge>
                                <Badge variant={ticket.status === 'abierto' ? 'destructive' : 'default'}>
                                  {ticket.status === 'abierto' ? 'Abierto' :
                                   ticket.status === 'en_proceso' ? 'En Proceso' :
                                   ticket.status === 'resuelto' ? 'Resuelto' : 'Cerrado'}
                                </Badge>
                              </div>
                            </div>
                            
                            <p className="text-slate-300 text-sm mb-3">{ticket.message}</p>
                            
                            {ticket.admin_response && (
                              <div className="bg-slate-700/50 p-3 rounded mb-3">
                                <p className="text-sm text-slate-300">{ticket.admin_response}</p>
                              </div>
                            )}
                            
                            {ticket.status === 'abierto' && (
                              <div className="flex space-x-2">
                                <Input
                                  placeholder="Escribir respuesta..."
                                  className="bg-slate-700 border-slate-600 text-white flex-1"
                                  onKeyPress={(e) => {
                                    if (e.key === 'Enter') {
                                      respondToTicket(ticket.id, e.target.value);
                                      e.target.value = '';
                                    }
                                  }}
                                />
                                <Button 
                                  size="sm"
                                  className="bg-green-600 hover:bg-green-700"
                                  onClick={(e) => {
                                    const input = e.target.parentElement.querySelector('input');
                                    if (input.value) {
                                      respondToTicket(ticket.id, input.value);
                                      input.value = '';
                                    }
                                  }}
                                >
                                  Responder
                                </Button>
                              </div>
                            )}
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* ADMIN USERS TAB */}
              <TabsContent value="users" className="space-y-6">
                <Card className="glassmorphism border-slate-600">
                  <CardHeader>
                    <CardTitle className="text-white flex items-center">
                      <Users className="w-5 h-5 mr-2" />
                      Gestión de Usuarios
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {allUsers.map((user) => (
                        <Card key={user.id} className="bg-slate-800/50 border-slate-600">
                          <CardContent className="p-4">
                            <div className="flex items-center justify-between mb-3">
                              <div>
                                <h4 className="font-Media text-white">{user.name}</h4>
                                <p className="text-sm text-slate-400">{user.email}</p>
                              </div>
                              <Badge variant={user.role === 'admin' ? 'destructive' : 'secondary'}>
                                {user.role}
                              </Badge>
                            </div>
                            
                            {user.goal_stats && (
                              <div className="space-y-2">
                                <div className="flex justify-between text-sm">
                                  <span className="text-slate-400">Metas totales:</span>
                                  <span className="text-white">{user.goal_stats.total_Metas}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                  <span className="text-slate-400">Activas:</span>
                                  <span className="text-white">{user.goal_stats.Activo_Metas}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                  <span className="text-slate-400">Completadas:</span>
                                  <span className="text-white">{user.goal_stats.Completado_Metas}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                  <span className="text-slate-400">Tasa de éxito:</span>
                                  <span className="text-white">{user.goal_stats.success_rate.toFixed(1)}%</span>
                                </div>
                                <Progress value={user.goal_stats.success_rate} className="h-2" />
                              </div>
                            )}
                            
                            <div className="mt-3 text-xs text-slate-500">
                              Registrado: {new Date(user.created_at).toLocaleDateString()}
                            </div>
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

            </>
          ) : (
            // USER PANEL
            <>
              <div className="flex justify-center mb-8">
                <TabsList className="grid grid-cols-4 bg-slate-800 border-slate-600 rounded-lg p-1 max-w-2xl w-full">
                  <TabsTrigger value="dashboard" className="data-[state=Activo]:bg-purple-600">
                    <BarChart3 className="w-4 h-4 mr-2" />
                    Tablero
                  </TabsTrigger>
                  <TabsTrigger value="metas" className="data-[state=Activo]:bg-purple-600">
                    <Target className="w-4 h-4 mr-2" />
                    Metas
                  </TabsTrigger>
                  <TabsTrigger value="progress" className="data-[state=Activo]:bg-purple-600">
                    <TrendingUp className="w-4 h-4 mr-2" />
                    Progreso
                  </TabsTrigger>
                  <TabsTrigger value="support" className="data-[state=Activo]:bg-purple-600">
                    <MessageSquare className="w-4 h-4 mr-2" />
                    Soporte
                  </TabsTrigger>
                </TabsList>
              </div>

              {/* USER SUPPORT TAB */}
              <TabsContent value="support" className="space-y-6">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {/* Create Ticket */}
                  <Card className="glassmorphism border-slate-600">
                    <CardHeader>
                      <CardTitle className="text-white">Contactar Soporte</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <form onSubmit={createSupportTicket} className="space-y-4">
                        <Input
                          placeholder="Asunto del ticket"
                          value={newTicket.subject}
                          onChange={(e) => setNewTicket({...newTicket, subject: e.target.value})}
                          required
                          className="bg-slate-700 border-slate-600 text-white"
                        />
                        <textarea
                          placeholder="Descripción del problema..."
                          value={newTicket.description}
                          onChange={(e) => setNewTicket({...newTicket, description: e.target.value})}
                          required
                          className="w-full p-3 bg-slate-700 border border-slate-600 rounded-md text-white placeholder-slate-400 resize-none h-32"
                        />
                        <select
                          value={newTicket.priority}
                          onChange={(e) => setNewTicket({...newTicket, priority: e.target.value})}
                          className="w-full p-3 bg-slate-700 border border-slate-600 rounded-md text-white"
                        >
                          <option value="baja">Prioridad Baja</option>
                          <option value="media">Prioridad Media</option>
                          <option value="alta">Prioridad Alta</option>
                        </select>
                        <Button 
                          type="submit" 
                          className="w-full bg-gradient-to-r from-purple-600 to-pink-600"
                          disabled={loading}
                        >
                          {loading ? 'Enviando...' : 'Crear Ticket'}
                        </Button>
                      </form>
                    </CardContent>
                  </Card>

                  {/* My Tickets */}
                  <Card className="glassmorphism border-slate-600">
                    <CardHeader>
                      <CardTitle className="text-white flex items-center justify-between">
                        <span>Mis Tickets</span>
                        {userTickets.some(ticket => ticket.admin_response && ticket.admin_response.trim() !== '') && (
                          <Badge className="bg-green-600 text-white">
                            ✉️ Hay Respuestas
                          </Badge>
                        )}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {userTickets.length > 0 ? userTickets.map((ticket) => (
                          <div key={ticket.id} className="p-4 border border-slate-600 rounded-lg">
                            <div className="flex justify-between items-start mb-2">
                              <h4 className="text-white font-Media">{ticket.subject}</h4>
                              <Badge 
                                className={
                                  ticket.status === 'abierto' ? 'bg-green-600' : 
                                  ticket.status === 'en_proceso' ? 'bg-yelBaja-600' : 'bg-slate-600'
                                }
                              >
                                {ticket.status === 'abierto' ? 'Abierto' :
                                 ticket.status === 'en_proceso' ? 'En Proceso' :
                                 ticket.status === 'resuelto' ? 'Resuelto' : 'Cerrado'}
                              </Badge>
                            </div>
                            
                            <div className="mb-3">
                              <p className="text-sm text-slate-500">Tu mensaje:</p>
                              <p className="text-slate-400 text-sm bg-slate-800/50 p-2 rounded">{ticket.message}</p>
                            </div>

                            {/* Mostrar respuesta del administrador si existe */}
                            {ticket.admin_response && ticket.admin_response.trim() !== '' && (
                              <div className="mb-3">
                                <p className="text-sm text-green-400 font-Media mb-1">✅ Respuesta del Administrador:</p>
                                <div className="bg-green-900/20 border border-green-600/30 p-3 rounded-lg">
                                  <p className="text-green-100 text-sm">{ticket.admin_response}</p>
                                </div>
                              </div>
                            )}

                            <p className="text-xs text-slate-500 mt-2">
                              Creado: {new Date(ticket.created_at).toLocaleDateString()}
                              {ticket.updated_at && ticket.updated_at !== ticket.created_at && (
                                <span className="ml-2">
                                  • Actualizado: {new Date(ticket.updated_at).toLocaleDateString()}
                                </span>
                              )}
                            </p>
                          </div>
                        )) : (
                          <p className="text-slate-400">No tienes tickets de soporte.</p>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              {!showGoalDetail && (
                <>
              {/* USER DASHBOARD */}
              <TabsContent value="dashboard" className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Total Metas</p>
                          <p className="text-2xl font-bold text-white">{Metas.length}</p>
                        </div>
                        <Target className="w-8 h-8 text-purple-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Activas</p>
                          <p className="text-2xl font-bold text-white">
                            {Metas.filter(g => g.status === 'activo').length}
                          </p>
                        </div>
                        <Calendar className="w-8 h-8 text-blue-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Completadas</p>
                          <p className="text-2xl font-bold text-white">
                            {Metas.filter(g => g.status === 'completado').length}
                          </p>
                        </div>
                        <Trophy className="w-8 h-8 text-green-400" />
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="glassmorphism border-slate-600">
                    <CardContent className="p-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-slate-400">Tasa Éxito</p>
                          <p className="text-2xl font-bold text-white">
                            {Metas.length > 0 ? Math.round((Metas.filter(g => g.status === 'completado').length / Metas.length) * 100) : 0}%
                          </p>
                        </div>
                        <CheckCircle2 className="w-8 h-8 text-emerald-400" />
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {/* Recent Metas */}
                <Card className="glassmorphism border-slate-600">
                  <CardHeader>
                    <CardTitle className="text-white">Metas Recientes</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {Metas.slice(0, 5).map((goal) => (
                        <div key={goal.id} className="flex items-center justify-between p-4 bg-slate-800/50 rounded-lg">
                          <div>
                            <h3 className="font-Media text-white">{goal.title}</h3>
                            <p className="text-sm text-slate-400">{translateCategory(goal.category)}</p>
                          </div>
                          <div className="flex items-center space-x-3">
                            <Badge 
                              variant={goal.status === 'completado' ? 'default' : 'secondary'}
                              className={
                                goal.status === 'completado' 
                                  ? 'bg-green-600 text-white' 
                                  : goal.status === 'activo'
                                  ? 'bg-blue-600 text-white'
                                  : 'bg-slate-600 text-white'
                              }
                            >
                              {translateStatus(goal.status)}
                            </Badge>
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => AbiertoGoalDetail(goal)}
                              className="border-purple-500 text-purple-400 hover:bg-purple-600 hover:text-white"
                            >
                              Ver Detalles
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Metas Tab */}
              <TabsContent value="metas" className="space-y-6">
                <div className="flex justify-between items-center">
                  <h2 className="text-2xl font-bold text-white">Mis Metas</h2>
                  
                  <Dialog>
                    <DialogTrigger asChild>
                      <Button className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700">
                        <PlusCircle className="w-4 h-4 mr-2" />
                        Nueva Meta
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="bg-slate-800 border-slate-600 text-white">
                      <DialogHeader>
                        <DialogTitle>Crear Nueva Meta</DialogTitle>
                      </DialogHeader>
                      
                      <form onSubmit={createGoal} className="space-y-4">
                        <Input
                          placeholder="Título de la meta"
                          value={newGoal.title}
                          onChange={(e) => setNewGoal({...newGoal, title: e.target.value})}
                          required
                          className="bg-slate-700 border-slate-600 text-white"
                        />
                        
                        <Textarea
                          placeholder="Descripción detallada"
                          value={newGoal.description}
                          onChange={(e) => setNewGoal({...newGoal, description: e.target.value})}
                          required
                          className="bg-slate-700 border-slate-600 text-white"
                        />
                        
                        <Select value={newGoal.category} onValueChange={(value) => setNewGoal({...newGoal, category: value})}>
                          <SelectTrigger className="bg-slate-700 border-slate-600 text-white">
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="salud">Salud</SelectItem>
                            <SelectItem value="carrera">Carrera</SelectItem>
                            <SelectItem value="finanzas">Finanzas</SelectItem>
                            <SelectItem value="educacion">Educación</SelectItem>
                            <SelectItem value="personal">Personal</SelectItem>
                          </SelectContent>
                        </Select>
                        
                        <div className="grid grid-cols-2 gap-4">
                          <div>
                            <label className="text-sm text-slate-400 block mb-2">
                              Plazo para completar (meses)
                            </label>
                            <Input
                              type="number"
                              min="1"
                              max="60"
                              value={newGoal.deadline_months}
                              onChange={(e) => setNewGoal({...newGoal, deadline_months: parseInt(e.target.value)})}
                              required
                              className="bg-slate-700 border-slate-600 text-white"
                            />
                          </div>
                          
                          <div>
                            <label className="text-sm text-slate-400 block mb-2">
                              Horas por semana que dedicarás
                            </label>
                            <Input
                              type="number"
                              step="0.5"
                              min="0.5"
                              max="40"
                              value={newGoal.time_commitment_hours_per_week}
                              onChange={(e) => setNewGoal({...newGoal, time_commitment_hours_per_week: parseFloat(e.target.value)})}
                              required
                              className="bg-slate-700 border-slate-600 text-white"
                            />
                          </div>
                        </div>
                        
                        <div>
                          <label className="text-sm text-slate-400 block mb-2">
                            📅 Fecha de inicio de la meta
                          </label>
                          <Input
                            type="date"
                            value={newGoal.target_date}
                            onChange={(e) => setNewGoal({...newGoal, target_date: e.target.value})}
                            required
                            className="bg-slate-700 border-slate-600 text-white"
                            placeholder="Selecciona cuándo comenzarás esta meta"
                          />
                        </div>
                        
                        <div>
                          <label className="text-sm text-slate-400 block mb-2">
                            Nivel de dificultad percibida
                          </label>
                          <Select 
                            value={newGoal.metadata.difficulty} 
                            onValueChange={(value) => setNewGoal({
                              ...newGoal, 
                              metadata: {...newGoal.metadata, difficulty: value}
                            })}
                          >
                            <SelectTrigger className="bg-slate-700 border-slate-600 text-white">
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="facil">Fácil</SelectItem>
                              <SelectItem value="media">Media</SelectItem>
                              <SelectItem value="dificil">Difícil</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        
                        <Button type="submit" disabled={loading} className="w-full bg-purple-600 hover:bg-purple-700">
                          {loading ? 'Creando...' : 'Crear Meta'}
                        </Button>
                      </form>
                    </DialogContent>
                  </Dialog>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {Metas.map((goal) => (
                    <Card key={goal.id} className="glassmorphism border-slate-600 hover:border-purple-500/50 transition-all">
                      <CardHeader>
                        <div className="flex justify-between items-start">
                          <CardTitle className="text-white text-lg">{goal.title}</CardTitle>
                          <Badge variant="outline" className="border-purple-500 text-purple-400">
                            {translateCategory(goal.category)}
                          </Badge>
                        </div>
                      </CardHeader>
                      
                      <CardContent className="space-y-4">
                        <p className="text-slate-300 text-sm">{goal.description}</p>
                        
                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div>
                            <span className="text-slate-400">Fecha inicio:</span>
                            <div className="text-white font-Media">{goal.target_date}</div>
                          </div>
                          <div>
                            <span className="text-slate-400">Fecha fin esperada:</span>
                            <div className="text-white font-Media">{calculateEndDate(goal.target_date, goal.deadline_months)}</div>
                          </div>
                          <div>
                            <span className="text-slate-400">Plazo:</span>
                            <div className="text-white font-Media">{goal.deadline_months || 'No especificado'} meses</div>
                          </div>
                          <div>
                            <span className="text-slate-400">Tiempo semanal:</span>
                            <div className="text-white font-Media">{goal.time_commitment_hours_per_week || 'No especificado'}h/semana</div>
                          </div>
                        </div>
                        
                        <div className="flex items-center justify-between">
                          <Badge 
                            className={
                              goal.status === 'completado' ? 'bg-green-600' :
                              goal.status === 'activo' ? 'bg-blue-600' :
                              'bg-slate-600'
                            }
                          >
                            {translateStatus(goal.status)}
                          </Badge>
                          
                          <div className="flex space-x-2">
                            <Button 
                              size="sm" 
                              variant="outline"
                              onClick={() => AbiertoGoalDetail(goal)}
                              className="border-purple-500 text-purple-400 hover:bg-purple-600 hover:text-white"
                            >
                              Ver Detalles
                            </Button>
                            
                            {goal.status === 'activo' && (
                              <Button 
                                size="sm"
                                onClick={() => updateGoalStatus(goal.id, 'completado')}
                                className="bg-green-600 hover:bg-green-700"
                              >
                                <CheckCircle2 className="w-4 h-4" />
                              </Button>
                            )}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>

              {/* Progress Tab */}
              <TabsContent value="progress" className="space-y-6">
                <div className="text-white">Progress content placeholder</div>
              </TabsContent>
            </>
          )}

          {/* GOAL DETAIL VIEW */}
          {user?.role !== 'admin' && showGoalDetail && selectedGoal && (
            <div className="space-y-6">
              {/* Back button and goal header */}
              <div className="flex items-center space-x-4 mb-6">
                <Button
                  variant="outline"
                  onClick={closeGoalDetail}
                  className="border-slate-600 text-slate-300 hover:bg-slate-700"
                >
                  ← Volver a Mis Metas
                </Button>
                <div>
                  <h1 className="text-3xl font-bold text-white">{selectedGoal.title}</h1>
                  <p className="text-slate-400">Detalles de la meta y estrategias</p>
                </div>
              </div>

              {/* Goal Information Card */}
              <Card className="glassmorphism border-slate-600">
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <CardTitle className="text-white text-xl">Información de la Meta</CardTitle>
                      <div className="flex items-center space-x-3 mt-2">
                        <Badge variant="outline" className="border-purple-500 text-purple-400">
                          {translateCategory(selectedGoal.category)}
                        </Badge>
                        <Badge 
                          className={
                            selectedGoal.status === 'completado' ? 'bg-green-600' :
                            selectedGoal.status === 'activo' ? 'bg-blue-600' :
                            'bg-slate-600'
                          }
                        >
                          {translateStatus(selectedGoal.status)}
                        </Badge>
                      </div>
                    </div>
                    {selectedGoal.status === 'activo' && (
                      <Button 
                        onClick={() => updateGoalStatus(selectedGoal.id, 'completado')}
                        className="bg-green-600 hover:bg-green-700"
                      >
                        <CheckCircle2 className="w-4 h-4 mr-2" />
                        Marcar como Completada
                      </Button>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-6">
                    <div>
                      <h4 className="text-lg font-Media text-white mb-2">Descripción</h4>
                      <p className="text-slate-300">{selectedGoal.description}</p>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                      <div className="space-y-2">
                        <h4 className="text-sm font-Media text-slate-400">Fecha de Inicio</h4>
                        <p className="text-white text-lg">{selectedGoal.target_date}</p>
                      </div>
                      <div className="space-y-2">
                        <h4 className="text-sm font-Media text-slate-400">Fecha Fin Esperada</h4>
                        <p className="text-white text-lg">{calculateEndDate(selectedGoal.target_date, selectedGoal.deadline_months)}</p>
                      </div>
                      <div className="space-y-2">
                        <h4 className="text-sm font-Media text-slate-400">Plazo</h4>
                        <p className="text-white text-lg">{selectedGoal.deadline_months || 'No especificado'} meses</p>
                      </div>
                      <div className="space-y-2">
                        <h4 className="text-sm font-Media text-slate-400">Tiempo Semanal</h4>
                        <p className="text-white text-lg">{selectedGoal.time_commitment_hours_per_week || 'No especificado'}h/semana</p>
                      </div>
                    </div>

                    {selectedGoal.metadata?.resources_available?.length > 0 && (
                      <div>
                        <h4 className="text-lg font-Media text-white mb-2">Recursos Disponibles</h4>
                        <div className="flex flex-wrap gap-2">
                          {selectedGoal.metadata.resources_available.map((resource, index) => (
                            <Badge key={index} variant="secondary" className="bg-slate-700 text-slate-300">
                              {resource}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    )}

                    {selectedGoal.metadata?.obstacles?.length > 0 && (
                      <div>
                        <h4 className="text-lg font-Media text-white mb-2">Obstáculos Identificados</h4>
                        <div className="flex flex-wrap gap-2">
                          {selectedGoal.metadata.obstacles.map((obstacle, index) => (
                            <Badge key={index} variant="secondary" className="bg-red-900/30 text-red-300 border-red-700">
                              {obstacle}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Strategy Section */}
              <Card className="glassmorphism border-slate-600">
                <CardHeader>
                  <div className="flex justify-between items-center">
                    <div>
                      <CardTitle className="text-white text-xl flex items-center">
                        <Brain className="w-6 h-6 mr-2 text-purple-400" />
                        Estrategias Personalizadas
                      </CardTitle>
                      <p className="text-slate-400">Estrategias Personalizadas generadas para esta meta</p>
                    </div>
                    <Button
                      onClick={() => generateStrategyForGoal(selectedGoal.id)}
                      disabled={loading}
                      className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                    >
                      <Brain className="w-4 h-4 mr-2" />
                      {loading ? 'Generando...' : 'Generar Nueva Estrategia'}
                    </Button>
                  </div>
                </CardHeader>
                <CardContent>
                  {goalStrategies.length > 0 ? (
                    <div className="space-y-6">
                      {goalStrategies.map((strategy) => (
                        <Card key={strategy.id} className="bg-slate-800/50 border-slate-600">
                          <CardContent className="p-6">
                            <div className="flex justify-between items-start mb-4">
                              <div>
                                <h4 className="text-lg font-Media text-white">Estrategia Personalizada</h4>
                                <p className="text-sm text-slate-400">
                                  Generada el {new Date(strategy.generated_at).toLocaleDateString()} a las{' '}
                                  {new Date(strategy.generated_at).toLocaleTimeString()}
                                </p>
                              </div>
                              {strategy.effectiveness_rating && (
                                <Badge variant="secondary" className="bg-green-700 text-green-200">
                                  Puntuación: {strategy.effectiveness_rating}/5
                                </Badge>
                              )}
                            </div>
                            
                            <div className="prose prose-invert max-w-none">
                              <div className="text-slate-300 whitespace-pre-wrap leading-relaxed">
                                {strategy.strategy_text}
                              </div>
                            </div>

                            {strategy.steps && strategy.steps.length > 0 && (
                              <div className="mt-6">
                                <h5 className="text-md font-Media text-white mb-3">Pasos Específicos:</h5>
                                <div className="space-y-2">
                                  {strategy.steps.map((step, index) => (
                                    <div key={index} className="flex items-start space-x-3 p-3 bg-slate-700/30 rounded">
                                      <div className="flex-shrink-0 w-6 h-6 bg-purple-600 text-white text-xs rounded-full flex items-center justify-center font-Media">
                                        {index + 1}
                                      </div>
                                      <div>
                                        <p className="text-slate-300">{step.action}</p>
                                        {step.metric && (
                                          <p className="text-xs text-slate-400 mt-1">Métrica: {step.metric}</p>
                                        )}
                                      </div>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}

                            <div className="mt-4 flex items-center justify-between">
                              <div className="text-xs text-slate-500">
                                ID de estrategia: {strategy.id}
                              </div>
                              <div className="flex items-center space-x-2">
                                <span className="text-xs text-slate-400">¿Te resultó útil esta estrategia?</span>
                                <Button size="sm" variant="outline" className="border-slate-600 text-slate-300 hover:bg-slate-700">
                                  👍 Útil
                                </Button>
                                <Button size="sm" variant="outline" className="border-slate-600 text-slate-300 hover:bg-slate-700">
                                  👎 No útil
                                </Button>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-12">
                      <Brain className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                      <h3 className="text-xl font-Media text-white mb-2">No hay estrategias generadas</h3>
                      <p className="text-slate-400 mb-6">
                        Aún no has generado ninguna estrategia para esta meta. ¡Genera tu primera estrategia Personalizada!
                      </p>
                      <Button
                        onClick={() => generateStrategyForGoal(selectedGoal.id)}
                        disabled={loading}
                        className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                      >
                        <Brain className="w-5 h-5 mr-2" />
                        {loading ? 'Generando...' : 'Generar Primera Estrategia'}
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          )}

          {/* Progress Tab */}
          <TabsContent value="progress" className="space-y-6">
            {/* Progress Statistics */}
            {progressStats && (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <Card className="glassmorphism border-slate-600">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-400">Total Checkpoints</p>
                        <p className="text-2xl font-bold text-white">{progressStats.total_checkpoints}</p>
                      </div>
                      <CheckCircle2 className="w-8 h-8 text-purple-400" />
                    </div>
                  </CardContent>
                </Card>

                <Card className="glassmorphism border-slate-600">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-400">Completados</p>
                        <p className="text-2xl font-bold text-green-400">{progressStats.Completado_checkpoints}</p>
                      </div>
                      <Trophy className="w-8 h-8 text-green-400" />
                    </div>
                  </CardContent>
                </Card>

                <Card className="glassmorphism border-slate-600">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-400">Pendientes</p>
                        <p className="text-2xl font-bold text-yelBaja-400">{progressStats.pending_checkpoints}</p>
                      </div>
                      <Clock className="w-8 h-8 text-yelBaja-400" />
                    </div>
                  </CardContent>
                </Card>

                <Card className="glassmorphism border-slate-600">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-400">Tasa Completado</p>
                        <p className="text-2xl font-bold text-blue-400">{progressStats.completion_rate}%</p>
                      </div>
                      <TrendingUp className="w-8 h-8 text-blue-400" />
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}

            {/* Checkpoints Actuales por Meta */}
            <div className="space-y-6">
              {Object.entries(userCheckpoints).map(([goalId, goalData]) => (
                <Card key={goalId} className="glassmorphism border-slate-600">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <div>
                        <CardTitle className="text-white text-lg">{goalData.goal.title}</CardTitle>
                        <p className="text-slate-400 text-sm">{goalData.goal.category} • {goalData.goal.deadline_months} meses • {goalData.goal.time_commitment_hours_per_week}h/semana</p>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge variant="outline" className="border-purple-500 text-purple-400">
                          {goalData.Completado_checkpoints}/{goalData.total_checkpoints} completados
                        </Badge>
                        <Badge 
                          className={
                            goalData.goal.status === 'completado' ? 'bg-green-600' :
                            goalData.goal.status === 'activo' ? 'bg-blue-600' :
                            'bg-slate-600'
                          }
                        >
                          {translateStatus(goalData.goal.status)}
                        </Badge>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    {goalData.current_checkpoint ? (
                      <div className="space-y-3">
                        <div 
                          className={`flex items-start space-x-4 p-4 rounded-lg border transition-all ${
                            goalData.current_checkpoint.is_overdue
                              ? 'bg-red-900/20 border-red-700'
                              : new Date(goalData.current_checkpoint.target_date) > new Date()
                              ? 'bg-gray-900/20 border-gray-600'
                              : 'bg-blue-900/20 border-blue-700'
                          }`}
                        >
                          <div className="flex-shrink-0 mt-1">
                            <input
                              type="checkbox"
                              checked={false}
                              onChange={(e) => updateCheckpoint(goalData.current_checkpoint.id, e.target.checked)}
                              disabled={loadingCheckpoint || new Date(goalData.current_checkpoint.target_date) > new Date()}
                              className="w-5 h-5 text-purple-600 bg-slate-700 border-slate-500 rounded focus:ring-purple-500 focus:ring-2 disabled:opacity-50 disabled:cursor-not-alBajaed"
                            />
                          </div>
                          
                          <div className="flex-1">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-Media text-white">
                                🎯 Checkpoint Actual - Semana {goalData.current_checkpoint.week_number}: {goalData.current_checkpoint.title}
                              </h4>
                              <div className="flex items-center space-x-2">
                                {goalData.current_checkpoint.is_overdue && (
                                  <Badge variant="destructive" className="text-xs">
                                    Atrasado
                                  </Badge>
                                )}
                                {new Date(goalData.current_checkpoint.target_date) > new Date() && (
                                  <Badge variant="outline" className="text-xs border-gray-500 text-gray-400">
                                    No disponible aún
                                  </Badge>
                                )}
                                <span className="text-xs text-slate-400">
                                  Fecha objetivo: {new Date(goalData.current_checkpoint.target_date).toLocaleDateString()}
                                </span>
                              </div>
                            </div>
                            
                            <p className="text-sm text-slate-300">
                              {goalData.current_checkpoint.description}
                            </p>
                            
                            {goalData.current_checkpoint.is_overdue && (
                              <div className="mt-3 p-3 bg-red-900/30 border border-red-700 rounded-lg">
                                <p className="text-red-300 text-sm flex items-center">
                                  <AlertCircle className="w-4 h-4 mr-2" />
                                  Este checkpoint está atrasado. Es importante completarlo para mantener el progreso en tu meta.
                                </p>
                              </div>
                            )}
                            
                            {new Date(goalData.current_checkpoint.target_date) > new Date() && (
                              <div className="mt-3 p-3 bg-blue-900/30 border border-blue-700 rounded-lg">
                                <p className="text-blue-300 text-sm flex items-center">
                                  <Clock className="w-4 h-4 mr-2" />
                                  Este checkpoint estará disponible el {new Date(goalData.current_checkpoint.target_date).toLocaleDateString()}. 
                                  Mantén el ritmo y prepárate para completarlo cuando llegue el momento.
                                </p>
                              </div>
                            )}
                            
                            <div className="mt-3 text-xs text-slate-500">
                              📊 Progreso General: {goalData.Completado_checkpoints} de {goalData.total_checkpoints} checkpoints completados
                            </div>
                          </div>
                        </div>
                      </div>
                    ) : goalData.total_checkpoints > 0 ? (
                      <div className="text-center py-8">
                        <Trophy className="w-12 h-12 text-green-500 mx-auto mb-3" />
                        <h4 className="text-lg font-Media text-green-300 mb-2">¡Todos los checkpoints completados!</h4>
                        <p className="text-slate-400">
                          Has completado todos los checkpoints de esta meta. ¡Excelente progreso!
                        </p>
                      </div>
                    ) : (
                      <div className="text-center py-8">
                        <CheckCircle2 className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                        <h4 className="text-lg font-Media text-white mb-2">Sin checkpoints disponibles</h4>
                        <p className="text-slate-400 mb-4">
                          Esta meta no tiene checkpoints de seguimiento. Genera una estrategia Personalizada para crear checkpoints automáticamente.
                        </p>
                        <Button
                          onClick={() => AbiertoGoalDetail(goalData.goal)}
                          className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                        >
                          <Brain className="w-4 h-4 mr-2" />
                          Generar Estrategia y Checkpoints
                        </Button>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))}
              
              {Object.keys(userCheckpoints).length === 0 && (
                <Card className="glassmorphism border-slate-600">
                  <CardContent className="text-center py-12">
                    <Target className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                    <h3 className="text-xl font-Media text-white mb-2">No hay checkpoints disponibles</h3>
                    <p className="text-slate-400 mb-6">
                      Crea una meta y genera una estrategia Personalizada para comenzar a hacer seguimiento con checkpoints automáticos.
                    </p>
                    <Button
                      onClick={() => setActivoTab('metas')}
                      className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                    >
                      <PlusCircle className="w-5 h-5 mr-2" />
                      Crear Primera Meta
                    </Button>
                  </CardContent>
                </Card>
              )}
            </div>
          </TabsContent>
            </>
          )}
        </Tabs>
      </main>
    </div>
  );
}

export default App;