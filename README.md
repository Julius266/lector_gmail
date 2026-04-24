# Gmail Reader

Lector de correos de Gmail que envía resúmenes diarios a Telegram.

## Estructura

```
gmail_reader/
├── src/
│   ├── config/      # Configuración desde .env
│   ├── gmail/      # Módulo Gmail API
│   ├── llm/        # Módulo OpenAI
│   ├── telegram/   # Módulo Telegram
│   └── main.py     # Scheduler principal
├── .env.example
└── requirements.txt
```

## Setup

1. **Crear archivo `.env`**:
   - Copia `.env.example` a `.env`
   - Completa las variables

2. **Obtener credenciales de Gmail**:
   - Ve a Google Cloud Console
   - Crea un proyecto
   - Habilita Gmail API
   - Crea credenciales OAuth 2.0
   - Descarga `credentials.json`

3. **Obtener token de Telegram**:
   - Habla con @BotFather en Telegram
   - Crea un bot y obtén el token
   - Obtén tu chat_id con @userinfobot

## Usage

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar scheduler (a la hora configurada)
python -m src.main

# Ejecutar ahora mismo
python -m src.main --now
```