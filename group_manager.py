from telegram import Update, ChatPermissions
from telegram.ext import ContextTypes
from datetime import datetime, timedelta
import re
from database import db

class GroupManager:
    def __init__(self):
        self.warned_users = {}
        self.user_message_times = {}
    
    async def handle_group_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message or not update.message.chat.type in ['group', 'supergroup']:
            return
        
        user_id = update.effective_user.id
        chat_id = update.message.chat.id
        message_text = update.message.text or ""
        
        # Verificar mensajes rápidos (anti-flood)
        if await self.is_flooding(user_id, chat_id):
            await self.mute_user(update, context, user_id, chat_id, 300)  # 5 minutos
            await update.message.reply_text(
                f"⚠️ @{update.effective_user.username} silenciado por 5 minutos por flood"
            )
            return
        
        # Verificar palabras prohibidas
        banned_words_found = await self.check_banned_words(message_text)
        if banned_words_found:
            await update.message.delete()
            await self.warn_user(update, context, user_id, chat_id, "palabra_prohibida")
            return
        
        # Verificar enlaces no autorizados
        if await self.contains_unauthorized_links(message_text):
            await update.message.delete()
            await self.warn_user(update, context, user_id, chat_id, "enlace_no_autorizado")
            return
    
    async def is_flooding(self, user_id, chat_id):
        key = f"{user_id}_{chat_id}"
        current_time = datetime.now()
        
        if key not in self.user_message_times:
            self.user_message_times[key] = []
        
        # Mantener solo mensajes de los últimos 10 segundos
        self.user_message_times[key] = [
            time for time in self.user_message_times[key] 
            if (current_time - time).seconds < 10
        ]
        
        # Agregar mensaje actual
        self.user_message_times[key].append(current_time)
        
        # Si hay más de 5 mensajes en 10 segundos, es flood
        return len(self.user_message_times[key]) > 5
    
    async def check_banned_words(self, message_text):
        from config import config
        message_lower = message_text.lower()
        return any(word in message_lower for word in config.BANNED_WORDS)
    
    async def contains_unauthorized_links(self, message_text):
        link_patterns = [r'http://', r'https://', r't\.me/', r'@']
        return any(re.search(pattern, message_text) for pattern in link_patterns)
    
    async def warn_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, chat_id, reason):
        if user_id not in self.warned_users:
            self.warned_users[user_id] = 0
        
        self.warned_users[user_id] += 1
        warnings = self.warned_users[user_id]
        
        reasons_text = {
            "palabra_prohibida": "uso de palabras prohibidas",
            "enlace_no_autorizado": "envío de enlaces no autorizados"
        }
        
        warning_msg = (
            f"⚠️ **Advertencia {warnings}/3** para "
            f"@{update.effective_user.username}\n"
            f"Razón: {reasons_text.get(reason, 'violación de reglas')}"
        )
        
        if warnings >= 3:
            await self.ban_user(update, context, user_id, chat_id)
            warning_msg = f"🚫 @{update.effective_user.username} expulsado por múltiples advertencias"
        
        await context.bot.send_message(chat_id=chat_id, text=warning_msg)
    
    async def mute_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, chat_id, seconds):
        until_date = datetime.now() + timedelta(seconds=seconds)
        permissions = ChatPermissions(
            can_send_messages=False,
            can_send_media_messages=False,
            can_send_polls=False,
            can_send_other_messages=False,
            can_add_web_page_previews=False,
            can_change_info=False,
            can_invite_users=False,
            can_pin_messages=False
        )
        
        await context.bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_id,
            permissions=permissions,
            until_date=until_date
        )
    
    async def ban_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, chat_id):
        await context.bot.ban_chat_member(chat_id=chat_id, user_id=user_id)
        # Desbanear después de 1 día
        unban_date = datetime.now() + timedelta(days=1)
        await context.bot.ban_chat_member(
            chat_id=chat_id, 
            user_id=user_id, 
            until_date=unban_date
        )

group_manager = GroupManager()