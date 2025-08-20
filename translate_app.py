#!/usr/bin/env python3

import re

def translate_app_to_spanish():
    """Traduce los textos principales de la aplicación al español"""
    
    # Diccionario de traducciones
    translations = {
        # Navegación y tabs
        'Analytics': 'Analíticas',
        'Dashboard': 'Tablero', 
        'Progress': 'Progreso',
        'Support': 'Soporte',
        'Settings': 'Configuración',
        'Profile': 'Perfil',
        'Overview': 'Resumen',
        
        # Botones y acciones
        'Loading...': 'Cargando...',
        'Create Goal': 'Crear Meta',
        'New Goal': 'Nueva Meta',
        'Add Goal': 'Agregar Meta',
        'Edit Goal': 'Editar Meta',
        'Delete Goal': 'Eliminar Meta',
        'Save Goal': 'Guardar Meta',
        'Cancel': 'Cancelar',
        'Submit': 'Enviar',
        'Save': 'Guardar',
        'Close': 'Cerrar',
        'Back': 'Volver',
        'Next': 'Siguiente',
        'Previous': 'Anterior',
        'Continue': 'Continuar',
        'Finish': 'Finalizar',
        'Complete': 'Completar',
        'Mark as Complete': 'Marcar como Completado',
        'Mark as Incomplete': 'Marcar como Incompleto',
        
        # Estados y mensajes
        'Success': 'Éxito',
        'Error': 'Error',
        'Warning': 'Advertencia',
        'Info': 'Información',
        'Loading': 'Cargando',
        'Saved': 'Guardado',
        'Updated': 'Actualizado',
        'Deleted': 'Eliminado',
        'Created': 'Creado',
        'Failed': 'Falló',
        'Completed': 'Completado',
        'In Progress': 'En Progreso',
        'Pending': 'Pendiente',
        'Active': 'Activo',
        'Inactive': 'Inactivo',
        
        # Formularios
        'Title': 'Título',
        'Description': 'Descripción',
        'Category': 'Categoría',
        'Priority': 'Prioridad',
        'Status': 'Estado',
        'Date': 'Fecha',
        'Time': 'Hora',
        'Name': 'Nombre',
        'Email': 'Correo',
        'Password': 'Contraseña',
        'Confirm Password': 'Confirmar Contraseña',
        'Message': 'Mensaje',
        'Subject': 'Asunto',
        'Comment': 'Comentario',
        'Notes': 'Notas',
        'Tags': 'Etiquetas',
        
        # Categorías comunes
        'Health': 'Salud',
        'Career': 'Carrera',
        'Finance': 'Finanzas',
        'Education': 'Educación',
        'Personal': 'Personal',
        'Business': 'Negocios',
        'Family': 'Familia',
        'Relationships': 'Relaciones',
        'Travel': 'Viajes',
        'Hobbies': 'Aficiones',
        
        # Prioridades
        'Low': 'Baja',
        'Medium': 'Media',
        'High': 'Alta',
        'Urgent': 'Urgente',
        'Critical': 'Crítica',
        
        # Tiempo
        'Today': 'Hoy',
        'Tomorrow': 'Mañana',
        'Yesterday': 'Ayer',
        'This Week': 'Esta Semana',
        'Next Week': 'Próxima Semana',
        'This Month': 'Este Mes',
        'Next Month': 'Próximo Mes',
        'This Year': 'Este Año',
        'Next Year': 'Próximo Año',
        
        # Números y estadísticas
        'Total': 'Total',
        'Count': 'Cantidad',
        'Average': 'Promedio',
        'Maximum': 'Máximo',
        'Minimum': 'Mínimo',
        'Percentage': 'Porcentaje',
        
        # Navegación
        'Home': 'Inicio',
        'Goals': 'Metas',
        'Strategies': 'Estrategias',
        'Reports': 'Reportes',
        'Help': 'Ayuda',
        'About': 'Acerca de',
        'Contact': 'Contacto',
        
        # Mensajes comunes
        'No data available': 'No hay datos disponibles',
        'No results found': 'No se encontraron resultados',
        'Please try again': 'Por favor, inténtalo de nuevo',
        'Something went wrong': 'Algo salió mal',
        'Are you sure?': '¿Estás seguro?',
        'This action cannot be undone': 'Esta acción no se puede deshacer',
        'Confirm': 'Confirmar',
        'Yes': 'Sí',
        'No': 'No',
        
        # Autenticación
        'Sign In': 'Iniciar Sesión',
        'Sign Up': 'Registrarse',
        'Sign Out': 'Cerrar Sesión',
        'Log In': 'Iniciar Sesión',
        'Log Out': 'Cerrar Sesión',
        'Register': 'Registrarse',
        'Forgot Password': 'Olvidé mi Contraseña',
        'Reset Password': 'Restablecer Contraseña',
        'Change Password': 'Cambiar Contraseña',
        
        # Textos específicos encontrados en el archivo
        'Create Account': 'Crear Cuenta',
        'Add New Goal': 'Agregar Nueva Meta',
        'Generate Strategy': 'Generar Estrategia',
        'View Details': 'Ver Detalles',
        'Mark Complete': 'Marcar Completado',
        'Weekly Progress': 'Progreso Semanal',
        'Monthly Report': 'Reporte Mensual',
        'Goal Management': 'Gestión de Metas',
        'User Management': 'Gestión de Usuarios',
        'Support Tickets': 'Tickets de Soporte',
        'All Goals': 'Todas las Metas',
        'My Goals': 'Mis Metas',
        'Active Goals': 'Metas Activas',
        'Completed Goals': 'Metas Completadas',
        'Goal Details': 'Detalles de la Meta',
        'Progress Tracking': 'Seguimiento de Progreso',
        'Strategy Generation': 'Generación de Estrategia',
        'Checkpoint': 'Punto de Control',
        'Checkpoints': 'Puntos de Control',
        'Weekly Checkpoint': 'Punto de Control Semanal',
        'Target Date': 'Fecha Objetivo',
        'Due Date': 'Fecha de Vencimiento',
        'Created Date': 'Fecha de Creación',
        'Last Updated': 'Última Actualización',
        'Time Remaining': 'Tiempo Restante',
        'Days Left': 'Días Restantes',
        'Weeks Left': 'Semanas Restantes',
        'Months Left': 'Meses Restantes',
        'Goal Progress': 'Progreso de la Meta',
        'Overall Progress': 'Progreso General',
        'Weekly Goal': 'Meta Semanal',
        'Monthly Goal': 'Meta Mensual',
        'Annual Goal': 'Meta Anual',
        'Smart Goal': 'Meta Inteligente',
        'Quick Goal': 'Meta Rápida',
        'Long Term Goal': 'Meta a Largo Plazo',
        'Short Term Goal': 'Meta a Corto Plazo'
    }
    
    return translations

# Ejecutar si se llama directamente
if __name__ == "__main__":
    print("Diccionario de traducciones creado exitosamente")
    translations = translate_app_to_spanish()
    print(f"Total de traducciones: {len(translations)}")