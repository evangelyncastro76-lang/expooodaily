#!/usr/bin/env python3
"""
Script para traducir completamente la aplicación DailyPath al español
"""

def translate_app_complete():
    with open('/app/frontend/src/App.js', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Diccionario completo de traducciones
    translations = {
        # Categorías de metas
        "'health'": "'salud'",
        '"health"': '"salud"',
        "'career'": "'carrera'",
        '"career"': '"carrera"',
        "'finance'": "'finanzas'",
        '"finance"': '"finanzas"',
        "'education'": "'educacion'",
        '"education"': '"educacion"',
        "'personal'": "'personal'",
        '"personal"': '"personal"',
        "'business'": "'negocios'",
        '"business"': '"negocios"',
        
        # Estados de metas
        "'active'": "'activo'",
        '"active"': '"activo"',
        "'completed'": "'completado'",
        '"completed"': '"completado"',
        "'paused'": "'pausado'",
        '"paused"': '"pausado"',
        "'abandoned'": "'abandonado'",
        '"abandoned"': '"abandonado"',
        
        # Estados de tickets
        "'open'": "'abierto'",
        '"open"': '"abierto"',
        "'closed'": "'cerrado'",
        '"closed"': '"cerrado"',
        "'resolved'": "'resuelto'",
        '"resolved"': '"resuelto"',
        "'in_progress'": "'en_proceso'",
        '"in_progress"': '"en_proceso"',
        
        # Prioridades
        "'low'": "'baja'",
        '"low"': '"baja"',
        "'medium'": "'media'",
        '"medium"': '"media"',
        "'high'": "'alta'",
        '"high"': '"alta"',
        "'urgent'": "'urgente'",
        '"urgent"': '"urgente"',
        
        # Dificultades
        "'easy'": "'facil'",
        '"easy"': '"facil"',
        "'hard'": "'dificil'",
        '"hard"': '"dificil"',
        
        # Categorías de soporte
        "'general'": "'general'",
        '"general"': '"general"',
        "'technical'": "'tecnico'",
        '"technical"': '"tecnico"',
        "'account'": "'cuenta'",
        '"account"': '"cuenta"',
        "'goals'": "'metas'",
        '"goals"': '"metas"',
        
        # Textos en selectores/opciones
        'Health': 'Salud',
        'Career': 'Carrera', 
        'Finance': 'Finanzas',
        'Education': 'Educación',
        'Personal': 'Personal',
        'Business': 'Negocios',
        
        'Active': 'Activo',
        'Completed': 'Completado',
        'Paused': 'Pausado',
        'Abandoned': 'Abandonado',
        
        'Low': 'Baja',
        'Medium': 'Media',
        'High': 'Alta',
        'Urgent': 'Urgente',
        
        'Easy': 'Fácil',
        'Hard': 'Difícil',
        
        'Open': 'Abierto',
        'Closed': 'Cerrado',
        'Resolved': 'Resuelto',
        'In Progress': 'En Proceso',
        
        'General': 'General',
        'Technical': 'Técnico',
        'Account': 'Cuenta',
        'Goals': 'Metas',
        
        # Textos específicos encontrados
        'category === "health"': 'category === "salud"',
        'category === "career"': 'category === "carrera"',
        'category === "finance"': 'category === "finanzas"',
        'category === "education"': 'category === "educacion"',
        'category === "personal"': 'category === "personal"',
        
        'status === "active"': 'status === "activo"',
        'status === "completed"': 'status === "completado"',
        'status === "paused"': 'status === "pausado"',
        'status === "abandoned"': 'status === "abandonado"',
        
        'priority === "low"': 'priority === "baja"',
        'priority === "medium"': 'priority === "media"',
        'priority === "high"': 'priority === "alta"',
        'priority === "urgent"': 'priority === "urgente"',
        
        'difficulty === "easy"': 'difficulty === "facil"',
        'difficulty === "medium"': 'difficulty === "media"',
        'difficulty === "hard"': 'difficulty === "dificil"',
        
        # Mapeos de traducción para mostrar
        'health': 'Salud',
        'career': 'Carrera',
        'finance': 'Finanzas', 
        'education': 'Educación',
        'personal': 'Personal',
        'business': 'Negocios',
        
        'active': 'Activo',
        'completed': 'Completado',
        'paused': 'Pausado',
        'abandoned': 'Abandonado',
        
        'low': 'Baja',
        'medium': 'Media',
        'high': 'Alta',
        'urgent': 'Urgente',
        
        'easy': 'Fácil',
        'hard': 'Difícil',
        
        'open': 'Abierto',
        'closed': 'Cerrado',
        'resolved': 'Resuelto',
        'in_progress': 'En Proceso',
        
        'general': 'General',
        'technical': 'Técnico',
        'account': 'Cuenta',
        'goals': 'Metas'
    }
    
    # Aplicar traducciones
    for english, spanish in translations.items():
        content = content.replace(english, spanish)
    
    # Escribir archivo traducido
    with open('/app/frontend/src/App.js', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Traducción completa aplicada a App.js")
    print(f"📊 {len(translations)} traducciones aplicadas")
    
    return len(translations)

if __name__ == "__main__":
    count = translate_app_complete()
    print(f"🎉 Traducción completada: {count} cambios realizados")