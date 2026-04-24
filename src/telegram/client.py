import logging
import requests

from src.config import Config


logger = logging.getLogger(__name__)


class TelegramClient:
    def __init__(self):
        self.bot_token = Config.TELEGRAM_BOT_TOKEN
        self.chat_id = Config.TELEGRAM_CHAT_ID
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
        logger.info("Cliente Telegram inicializado")

    def send_message(self, text: str) -> bool:
        url = f"{self.api_url}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text
        }
        
        try:
            response = requests.post(url, json=payload, timeout=15)
        except Exception:
            logger.exception("Error de red al enviar mensaje a Telegram")
            return False

        ok = response.status_code == 200
        if ok:
            logger.info("Mensaje enviado a Telegram")
        else:
            logger.error(
                "Telegram respondio con status=%s body=%s",
                response.status_code,
                response.text,
            )
        return ok

    def send_message_with_retry(self, text: str, retries: int = 3) -> bool:
        for attempt in range(retries):
            try:
                logger.debug("Intento de envio a Telegram %s/%s", attempt + 1, retries)
                if self.send_message(text):
                    return True
            except Exception as e:
                logger.exception("Fallo en intento %s/%s de Telegram", attempt + 1, retries)
                if attempt == retries - 1:
                    raise e
        return False