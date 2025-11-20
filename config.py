import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # TU BOT TOKEN - NUNCA LO COMPARTAS
    BOT_TOKEN = os.getenv('BOT_TOKEN', '8432927280:AAFuLutyGrzVCOIKrMPlYuif8gkzPlIBP_0')
    
    # Configuración de administración
    ADMIN_CHAT_ID = -100123456789  # Reemplaza con tu chat ID de admin
    
    # Palabras clave para monitoreo
    ALERT_KEYWORDS = ['urgente', 'emergencia', 'error', 'problema', 'ayuda', 'soporte']
    BANNED_WORDS = ['spam', 'estafa', 'contenido prohibido', 'phishing']
    
    # Configuración de grupos
    MONITORED_GROUPS = [-100111111111, -100222222222]  # IDs de grupos a monitorear
    
    # Configuración de reportes
    REPORT_TIME = "08:00"  # Hora para reporte diario

config = Config()