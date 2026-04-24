import logging
import time
from datetime import datetime

from src.config import Config
from src.gmail import GmailClient
from src.llm import LLMClient
from src.telegram import TelegramClient

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class EmailDigestScheduler:
    def __init__(self):
        logger.info("Inicializando scheduler de digest")
        self.gmail_client = GmailClient()
        self.llm_client = LLMClient()
        self.telegram_client = TelegramClient()
        logger.info("Clientes inicializados")

    def run_digest(self):
        logger.info("Iniciando ejecucion de digest")
        try:
            logger.info("Obteniendo correos recientes...")
            emails = self.gmail_client.get_recent_emails(
                max_results=Config.MAX_EMAILS_TO_PROCESS,
                hours_back=Config.GMAIL_HOURS_BACK,
            )
            
            logger.info(f"Procesando {len(emails)} correos...")
            summary = self.llm_client.summarize_emails(emails)
            
            logger.info("Enviando resumen a Telegram...")
            message = f"Resumen de Correos\n\n{summary}"
            sent = self.telegram_client.send_message_with_retry(message)
            if not sent:
                logger.error("No se pudo enviar el resumen a Telegram")
                return False
            
            logger.info("Digest completado exitosamente")
            return True
            
        except Exception as e:
            logger.exception("Error en el digest")
            self.telegram_client.send_message(
                f"❌ Error al generar el digest: {str(e)}"
            )
            return False

    def should_run_today(self) -> bool:
        now = datetime.now()
        
        if now.hour == Config.SCHEDULE_HOUR and now.minute == Config.SCHEDULE_MINUTE:
            logger.debug("Horario coincidente para ejecucion diaria")
            return True
        return False

    def start(self):
        logger.info(
            f"Scheduler iniciado. Ejecutando a las "
            f"{Config.SCHEDULE_HOUR:02d}:{Config.SCHEDULE_MINUTE:02d}"
        )
        self.last_run_date = None
        
        while True:
            now = datetime.now()
            
            if self.last_run_date != now.date() and self.should_run_today():
                self.last_run_date = now.date()
                self.run_digest()
                time.sleep(60)
            elif self.should_run_today():
                time.sleep(30)
            
            time.sleep(30)


def main():
    try:
        Config.validate()
        logger.info("Configuracion validada correctamente")
    except ValueError as e:
        logger.error("Error de configuracion: %s", e)
        return

    scheduler = EmailDigestScheduler()
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--now":
        scheduler.run_digest()
    else:
        scheduler.start()


if __name__ == "__main__":
    main()