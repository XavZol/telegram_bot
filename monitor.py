from telegram import Update
from telegram.ext import ContextTypes
import re
from datetime import datetime
from database import db

class AdvancedMonitor:
    def __init__(self):
        self.alert_cooldown = {}
    
    async def monitor_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message or not update.message.text:
            return
        
        user_id = update.effective_user.id
        message_text = update.message.text
        chat_type = update.message.chat.type
        
        # Actualizar estadísticas
        db.update_statistics()
        
        # Monitoreo de palabras clave
        await self.check_keywords(update, context, user_id, message_text, chat_type)
        
        # Monitoreo de menciones
        await self.check_mentions(update, context, message_text, chat_type)
        
        # Monitoreo de actividad sospechosa
        await self.check_suspicious_activity(update, context, user_id, message_text)
    
    async def check_keywords(self, update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, message_text, chat_type):
        from config import config
        
        for keyword in config.ALERT_KEYWORDS:
            if re.search(r'\b' + re.escape(keyword) + r'\b', message_text, re.IGNORECASE):
                await self.send_alert(
                    context, 
                    f"PALABRA_CLAVE_{keyword.upper()}",
                    user_id,
                    update.effective_user.full_name,
                    message_text,
                    chat_type
                )
                break
    
    async def check_mentions(self, update: Update, context: ContextTypes.DEFAULT_TYPE, message_text, chat_type):
        mentions = re.findall(r'@(admin|moderador|soporte)', message_text, re.IGNORECASE)
        if mentions:
            await self.send_alert(
                context,
                "MENCIÓN_ADMIN",
                update.effective_user.id,
                update.effective_user.full_name,
                message_text,
                chat_type
            )
    
    async def check_suspicious_activity(self, update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, message_text):
        # Detectar posible spam
        if len(message_text) > 500:  # Mensaje muy largo
            await self.send_alert(
                context,
                "MENSAJE_LARGO",
                user_id,
                update.effective_user.full_name,
                "Mensaje muy largo detectado",
                update.message.chat.type
            )
        
        # Detectar muchas mayúsculas (gritando)
        if len(re.findall(r'[A-Z]', message_text)) > len(message_text) * 0.7:
            await self.send_alert(
                context,
                "TEXTO_GRITANDO",
                user_id,
                update.effective_user.full_name,
                "Posible spam con mayúsculas",
                update.message.chat.type
            )
    
    async def send_alert(self, context: ContextTypes.DEFAULT_TYPE, alert_type, user_id, user_name, message, chat_type):
        # Evitar alertas duplicadas en corto tiempo
        cooldown_key = f"{user_id}_{alert_type}"
        last_alert = self.alert_cooldown.get(cooldown_key)
        
        if last_alert and (datetime.now() - last_alert).seconds < 300:  # 5 minutos
            return
        
        self.alert_cooldown[cooldown_key] = datetime.now()
        
        alert_message = (
            f"🚨 **ALERTA {alert_type}**\n\n"
            f"**Usuario:** {user_name}\n"
            f"**ID:** `{user_id}`\n"
            f"**Chat:** {chat_type}\n"
            f"**Mensaje:** {message[:200]}{'...' if len(message) > 200 else ''}\n"
            f"**Hora:** {datetime.now().strftime('%H:%M:%S')}"
        )
        
        # Log en base de datos
        db.log_alert(user_id, alert_type, message)
        
        # Enviar alerta al admin
        await context.bot.send_message(
            chat_id=context.bot_data['admin_chat_id'],
            text=alert_message,
            parse_mode='Markdown'
        )

advanced_monitor = AdvancedMonitor()