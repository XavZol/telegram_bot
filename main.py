from telegram.ext import Application, MessageHandler, filters, ChatMemberHandler
import logging
from config import config
from database import db
from auto_replies import auto_reply
from group_manager import group_manager
from monitor import advanced_monitor
from welcome_system import welcome_system
from report_system import ReportSystem

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class TelegramBot:
    def __init__(self):
        self.application = Application.builder().token(config.BOT_TOKEN).build()
        self.setup_handlers()
        
        # Inicializar sistema de reportes después de la aplicación
        self.report_system = ReportSystem(self.application)
    
    def setup_handlers(self):
        # Guardar admin_chat_id en bot_data
        self.application.bot_data['admin_chat_id'] = config.ADMIN_CHAT_ID
        
        # Manejar todos los mensajes de texto
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            self.handle_message
        ))
        
        # Manejar nuevos miembros (CORREGIDO: usar el método correcto)
        self.application.add_handler(ChatMemberHandler(
            welcome_system.welcome_new_member, 
            ChatMemberHandler.CHAT_MEMBER
        ))
        
        # Comando para reporte instantáneo
        self.application.add_handler(MessageHandler(
            filters.COMMAND & filters.Regex(r'^/report$'), 
            self.send_instant_report
        ))
    
    async def handle_message(self, update, context):
        try:
            # Procesar auto-respuestas
            await auto_reply.process_message(update, context)
            
            # Gestión de grupos (si es un grupo)
            if update.message.chat.type in ['group', 'supergroup']:
                await group_manager.handle_group_message(update, context)
            
            # Monitoreo avanzado
            await advanced_monitor.monitor_message(update, context)
            
            # Actualizar base de datos
            db.update_statistics()
            
        except Exception as e:
            logging.error(f"Error en handle_message: {e}")
            # Enviar error al admin
            await context.bot.send_message(
                chat_id=config.ADMIN_CHAT_ID,
                text=f"❌ **Error en el bot:** `{str(e)}`",
                parse_mode='Markdown'
            )
    
    async def send_instant_report(self, update, context):
        # Verificar que sea el admin
        if update.effective_user.id != config.ADMIN_CHAT_ID:
            await update.message.reply_text("❌ Solo admins pueden usar este comando")
            return
        
        from report_system import ReportSystem
        report_system = ReportSystem(self.application)
        await report_system.send_instant_report(context)
        await update.message.reply_text("📊 Reporte generado y enviado!")

    def run(self):
        print("🤖 Bot iniciado con todas las funcionalidades!")
        print(f"✅ Auto-respuestas avanzadas")
        print(f"✅ Gestión completa de grupos") 
        print(f"✅ Monitoreo y alertas avanzado")
        print(f"✅ Sistema de bienvenida automática")
        print(f"✅ Sistema de reportes automático")
        print("Bot en ejecución...")
        
        self.application.run_polling()

if __name__ == "__main__":
    bot = TelegramBot()
    bot.run()