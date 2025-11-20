from telegram.ext import ContextTypes
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import sqlite3

class ReportSystem:
    def __init__(self, application):
        self.application = application
        self.scheduler = BackgroundScheduler()
        self.setup_scheduler()
    
    def setup_scheduler(self):
        # Reporte diario a las 8:00 AM
        self.scheduler.add_job(
            self.send_daily_report,
            CronTrigger(hour=8, minute=0),
            id='daily_report'
        )
        
        # Reporte semanal los lunes a las 9:00 AM
        self.scheduler.add_job(
            self.send_weekly_report,
            CronTrigger(day_of_week='mon', hour=9, minute=0),
            id='weekly_report'
        )
        
        self.scheduler.start()
    
    async def send_daily_report(self):
        conn = sqlite3.connect('telegram_bot.db')
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        # Obtener estadísticas del día
        cursor.execute(
            "SELECT messages_processed, alerts_generated, users_served FROM statistics WHERE date = ?",
            (today,)
        )
        today_stats = cursor.fetchone() or (0, 0, 0)
        
        # Obtener alertas del día
        cursor.execute(
            "SELECT COUNT(*), alert_type FROM alerts WHERE DATE(timestamp) = ? GROUP BY alert_type",
            (today,)
        )
        alert_stats = cursor.fetchall()
        
        report_text = (
            f"📊 **REPORTE DIARIO - {today}**\n\n"
            f"📨 **Mensajes procesados:** {today_stats[0]}\n"
            f"🚨 **Alertas generadas:** {today_stats[1]}\n"
            f"👥 **Usuarios atendidos:** {today_stats[2]}\n\n"
            f"**Desglose de alertas:**\n"
        )
        
        for count, alert_type in alert_stats:
            report_text += f"• {alert_type}: {count}\n"
        
        if not alert_stats:
            report_text += "• No hubo alertas hoy\n"
        
        # Enviar reporte
        await self.application.bot.send_message(
            chat_id=self.application.bot_data['admin_chat_id'],
            text=report_text,
            parse_mode='Markdown'
        )
        
        conn.close()
    
    async def send_weekly_report(self):
        conn = sqlite3.connect('telegram_bot.db')
        cursor = conn.cursor()
        
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        # Obtener estadísticas de la semana
        cursor.execute(
            "SELECT SUM(messages_processed), SUM(alerts_generated), SUM(users_served) FROM statistics WHERE date >= ?",
            (week_ago,)
        )
        week_stats = cursor.fetchone() or (0, 0, 0)
        
        # Alertas más comunes
        cursor.execute(
            "SELECT alert_type, COUNT(*) FROM alerts WHERE DATE(timestamp) >= ? GROUP BY alert_type ORDER BY COUNT(*) DESC LIMIT 5",
            (week_ago,)
        )
        top_alerts = cursor.fetchall()
        
        report_text = (
            f"📈 **REPORTE SEMANAL**\n\n"
            f"📅 **Período:** Últimos 7 días\n\n"
            f"📊 **Estadísticas Totales:**\n"
            f"• Mensajes procesados: {week_stats[0]}\n"
            f"• Alertas generadas: {week_stats[1]}\n"
            f"• Usuarios atendidos: {week_stats[2]}\n\n"
            f"🚨 **Alertas más comunes:**\n"
        )
        
        for alert_type, count in top_alerts:
            report_text += f"• {alert_type}: {count}\n"
        
        if not top_alerts:
            report_text += "• No hubo alertas esta semana\n"
        
        await self.application.bot.send_message(
            chat_id=self.application.bot_data['admin_chat_id'],
            text=report_text,
            parse_mode='Markdown'
        )
        
        conn.close()

    async def send_instant_report(self, context: ContextTypes.DEFAULT_TYPE):
        """Reporte instantáneo on-demand"""
        await self.send_daily_report()