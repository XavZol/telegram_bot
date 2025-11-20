from telegram import Update
from telegram.ext import ContextTypes

class WelcomeSystem:
    async def welcome_new_member(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message or not update.message.new_chat_members:
            return
        
        for new_member in update.message.new_chat_members:
            welcome_text = (
                f"👋 ¡Bienvenido/a {new_member.first_name} al grupo!\n\n"
                f"📋 **Reglas del grupo:**\n"
                f"• Respeto mutuo siempre\n"
                f"• No spam o autopromoción\n"
                f"• Contenido apropiado\n"
                f"• Dudas pregunta a los admins\n\n"
                f"🌐 **Recursos importantes:**\n"
                f"• [Website oficial](https://tudominio.com)\n"
                f"• [Soporte técnico](https://tudominio.com/soporte)\n"
                f"• [Documentación](https://tudominio.com/docs)"
            )
            
            # Mensaje de bienvenida en el grupo
            await update.message.reply_text(
                welcome_text,
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
            
            # Mensaje privado de bienvenida
            try:
                await context.bot.send_message(
                    chat_id=new_member.id,
                    text=(
                        f"Hola {new_member.first_name}! 👋\n\n"
                        f"Gracias por unirte a nuestra comunidad. "
                        f"Si necesitas ayuda, no dudes en preguntar."
                    )
                )
            except:
                pass  # Usuario no permite mensajes privados

welcome_system = WelcomeSystem()