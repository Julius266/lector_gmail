import logging
from typing import List, Dict

from openai import OpenAI

from src.config import Config


logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        logger.info("Cliente OpenAI inicializado")

    def summarize_emails(self, emails: List[Dict]) -> str:
        if not emails:
            logger.info("No hay correos para resumir")
            return "No hay correos nuevos para resumir."

        logger.info("Generando resumen con %s correos", len(emails))
        emails_text = self._format_emails(emails)
        
        prompt = f"""Eres un asistente inteligente que analiza correos y los resume en un formato PRIORITARIO y ACCIONABLE.

Tu tarea:
1. Clasifica cada correo en una de estas categorías:
   🔴 IMPORTANTE → Seguridad, cuentas, temas críticos
   🟡 RELEVANTE → Trabajo, notificaciones útiles
   🔵 OPCIONAL → Promociones, ofertas
   ⚪ IGNORAR → Spam, contenido irrelevante o entretenimiento

2. Genera una salida EXACTAMENTE con este formato:

📬 Resumen inteligente

🔴 IMPORTANTE
[Remitente] → [Resumen en una línea]
👉 [Acción sugerida]

🟡 RELEVANTE
...

🔵 OPCIONAL
...

⚪ IGNORAR
...

Reglas:
- Máximo 1 línea por correo
- Lenguaje claro y directo
- Siempre incluye una acción sugerida SOLO para IMPORTANTE, RELEVANTE y OPCIONAL
- NO repitas información innecesaria
- NO uses párrafos largos
Correos:

{emails_text}

"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente experto en productividad que prioriza correos y sugiere acciones claras."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1000
            )
        except Exception:
            logger.exception("Fallo al solicitar resumen al modelo")
            raise

        logger.info("Resumen generado correctamente por el modelo")
        return response.choices[0].message.content

    def _format_emails(self, emails: List[Dict]) -> str:
        lines = []
        for i, email in enumerate(emails, 1):
            lines.append(
                f"{i}. De: {email['sender']}\n"
                f"   Asunto: {email['subject']}\n"
                f"   Vista previa: {email['snippet']}\n"
            )
        return "\n".join(lines)