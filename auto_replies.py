from telegram import Update
from telegram.ext import ContextTypes
import json
from database import db
import random

class AutoReplySystem:
    def __init__(self):
        self.state_responses = {
            None: self.handle_initial_state,
            'awaiting_choice': self.handle_choice,
            'awaiting_issue': self.handle_issue,
            'awaiting_feedback': self.handle_feedback  # CORREGIDO: Ahora existe
        }
    
    async def process_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        message_text = update.message.text.lower() if update.message.text else ""
        current_state, user_data = db.get_user_state(user_id)
        
        handler = self.state_responses.get(current_state, self.handle_initial_state)
        await handler(user_id, message_text, update, context)
    
    async def handle_initial_state(self, user_id, message_text, update, context):
        responses = {
            'hola': "¡Hola! ¿En qué puedo ayudarte?\n\n"
                   "1️⃣ **Información de precios**\n"
                   "2️⃣ **Soporte técnico**\n"
                   "3️⃣ **Horarios de atención**\n"
                   "4️⃣ **Hablar con humano**",
            
            'precio': "💎 **Nuestros planes:**\n\n"
                     "• **Básico**: $10/mes\n"
                     "• **Pro**: $25/mes  \n"
                     "• **Enterprise**: $50/mes\n\n"
                     "¿Qué plan te interesa?",
            
            'ayuda': "🆘 **Centro de ayuda**\n\n"
                    "Escribe tu pregunta específica y te ayudaré"
        }
        
        for keyword, response in responses.items():
            if keyword in message_text:
                await update.message.reply_text(response, parse_mode='Markdown')
                
                if keyword == 'hola':
                    db.set_user_state(user_id, 'awaiting_choice')
                return
        
        # Respuesta por defecto
        default_responses = [
            "No entendí tu mensaje. ¿Puedes reformular?",
            "¿En qué puedo ayudarte? Escribe 'hola' para ver opciones",
            "No tengo una respuesta para eso aún. ¿Necesitas ayuda específica?"
        ]
        
        await update.message.reply_text(random.choice(default_responses))
    
    async def handle_choice(self, user_id, message_text, update, context):
        if '1' in message_text or 'precio' in message_text:
            await update.message.reply_text(
                "💰 **Detalles de precios:**\n\n"
                "**Básico ($10):**\n• 10GB almacenamiento\n• Soporte básico\n\n"
                "**Pro ($25):**\n• 50GB almacenamiento\n• Soporte prioritario\n• API access\n\n"
                "**Enterprise ($50):**\n• Almacenamiento ilimitado\n• Soporte 24/7\n• Custom features",
                parse_mode='Markdown'
            )
            db.set_user_state(user_id, None)
        
        elif '2' in message_text or 'soporte' in message_text:
            await update.message.reply_text("🔧 **Soporte Técnico**\n\nDescribe tu problema en detalle:")
            db.set_user_state(user_id, 'awaiting_issue')
        
        elif '3' in message_text or 'horario' in message_text:
            await update.message.reply_text(
                "🕐 **Horarios de atención:**\n\n"
                "• Lunes a Viernes: 9:00 - 18:00\n"
                "• Sábados: 10:00 - 14:00\n"
                "• Domingos: Cerrado"
            )
            db.set_user_state(user_id, None)
        
        elif '4' in message_text or 'humano' in message_text:
            await update.message.reply_text(
                "👨‍💼 Un agente humano te contactará pronto.\n"
                "Tiempo de espera estimado: 5-10 minutos"
            )
            db.set_user_state(user_id, None)
    
    async def handle_issue(self, user_id, message_text, update, context):
        # Guardar el issue reportado
        issue_data = {
            'issue': message_text,
            'timestamp': str(update.message.date)
        }
        db.set_user_state(user_id, 'issue_reported', issue_data)
        
        await update.message.reply_text(
            "✅ **Problema registrado**\n\n"
            "Hemos recibido tu reporte. Nuestro equipo te contactará pronto.\n"
            "ID de ticket: #" + str(user_id)[-6:]
        )
        
        # Notificar al admin
        from config import config
        await context.bot.send_message(
            chat_id=config.ADMIN_CHAT_ID,
            text=f"🚨 **NUEVO TICKET DE SOPORTE**\n\n"
                 f"Usuario: {update.effective_user.full_name}\n"
                 f"ID: `{user_id}`\n"
                 f"Problema: {message_text}\n"
                 f"Ticket: #{str(user_id)[-6:]}",
            parse_mode='Markdown'
        )
    
    async def handle_feedback(self, user_id, message_text, update, context):
        """Manejar estado de feedback - NUEVO MÉTODO AGREGADO"""
        # Guardar feedback
        feedback_data = {
            'feedback': message_text,
            'timestamp': str(update.message.date)
        }
        db.set_user_state(user_id, 'feedback_received', feedback_data)
        
        await update.message.reply_text(
            "❤️ **¡Gracias por tu feedback!**\n\n"
            "Tu opinión es muy importante para nosotros. "
            "Lo tendremos en cuenta para mejorar nuestro servicio."
        )
        
        # Notificar al admin sobre el feedback
        from config import config
        await context.bot.send_message(
            chat_id=config.ADMIN_CHAT_ID,
            text=f"📝 **NUEVO FEEDBACK RECIBIDO**\n\n"
                 f"Usuario: {update.effective_user.full_name}\n"
                 f"ID: `{user_id}`\n"
                 f"Feedback: {message_text}",
            parse_mode='Markdown'
        )

auto_reply = AutoReplySystem()