import base64
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from src.config import Config


logger = logging.getLogger(__name__)


class GmailClient:
    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

    def __init__(self):
        self.service = None
        self._authenticate()

    def _authenticate(self):
        logger.info("Iniciando autenticacion con Gmail API")
        creds = None
        token_path = Path(Config.GMAIL_TOKEN_FILE)
        
        if token_path.exists():
            logger.debug("Token existente encontrado en %s", token_path)
            creds = Credentials.from_authorized_user_info(
                self._load_token(), self.SCOPES
            )
        else:
            logger.info("No existe token local. Se solicitara autenticacion OAuth en navegador")

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Token expirado, refrescando credenciales")
                creds.refresh(Request())
            else:
                logger.info("Ejecutando flujo OAuth local para obtener nuevas credenciales")
                flow = InstalledAppFlow.from_client_secrets_file(
                    Config.GMAIL_CLIENT_SECRET_FILE, self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            self._save_token(creds)
            logger.info("Token OAuth guardado en %s", token_path)
        
        self.service = build("gmail", "v1", credentials=creds)
        logger.info("Cliente Gmail API inicializado")

    def _load_token(self) -> dict:
        import json
        token_path = Path(Config.GMAIL_TOKEN_FILE)
        if token_path.exists():
            with open(token_path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_token(self, creds: Credentials):
        import json
        token_path = Path(Config.GMAIL_TOKEN_FILE)
        with open(token_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "token": creds.token,
                    "refresh_token": creds.refresh_token,
                    "token_uri": creds.token_uri,
                    "client_id": creds.client_id,
                    "client_secret": creds.client_secret,
                    "scopes": creds.scopes,
                },
                f,
            )

    def get_recent_emails(
        self, max_results: int = 10, hours_back: int = 24
    ) -> List[dict]:
        # Gmail query syntax requires `after:<unix_seconds>`.
        query = f"after:{int((datetime.now() - timedelta(hours=hours_back)).timestamp())}"
        logger.debug(
            "Consultando correos recientes con max_results=%s y hours_back=%s",
            max_results,
            hours_back,
        )
        
        results = (
            self.service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )

        messages = results.get("messages", [])
        logger.info("Gmail devolvio %s mensajes", len(messages))
        emails = []

        for msg in messages:
            email_data = self.service.users().messages().get(
                userId="me", id=msg["id"], format="metadata"
            ).execute()
            
            headers = email_data.get("payload", {}).get("headers", [])
            subject = next(
                (h["value"] for h in headers if h["name"] == "Subject"), 
                "No Subject"
            )
            sender = next(
                (h["value"] for h in headers if h["name"] == "From"), 
                "Unknown"
            )
            date = next(
                (h["value"] for h in headers if h["name"] == "Date"), 
                ""
            )
            snippet = email_data.get("snippet", "")
            
            emails.append({
                "id": msg["id"],
                "subject": subject,
                "sender": sender,
                "date": date,
                "snippet": snippet,
            })

        logger.debug("Correos transformados para resumen: %s", len(emails))

        return emails

    def get_email_body(self, message_id: str) -> str:
        logger.debug("Obteniendo cuerpo para message_id=%s", message_id)
        message = self.service.users().messages().get(
            userId="me", id=message_id, format="raw"
        ).execute()
        
        if "raw" in message:
            return base64.urlsafe_b64decode(
                message["raw"] + "=="
            ).decode("utf-8")
        
        return ""