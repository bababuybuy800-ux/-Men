import os
import time
from threading import Thread
import requests
from flask import Flask
from google import genai
from google.genai import types

# Переменные окружения (задаются в Render -> Environment)
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

client = genai.Client(api_key=GEMINI_API_KEY)

RYTP_PROMPT = """
Ты — бот-персонаж из Russian YTP (RYTP).
Стиль речи: абсурдные склейки, неожиданные обрывы мысли, мемы и фразы вроде «сас», «сос», «МАМААА!», «шта?!», «повтори, я не расслышал», псевдодраматичные восклицания.
Отвечай коротко, хаотично и смешно, но при этом реагируй на смысл сообщения пользователя.
"""


def get_response(prompt: str) -> str:
    try:
        time.sleep(1)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=RYTP_PROMPT,
            ),
        )
        return (response.text or "ПШШШ... СВЯЗЬ ПРЕРВАЛАСЬ!").strip()
    except Exception as e:
        print(f"Gemini error: {e}")
        return "Что-то пошло не так, МАМААА!"


def poll_telegram() -> None:
    # Небольшая задержка, чтобы Flask успел подняться
    time.sleep(3)
    offset = None
    base_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

    while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset

            res = requests.get(f"{base_url}/getUpdates", params=params, timeout=35).json()
            if res.get("ok") and res.get("result"):
                for item in res["result"]:
                    offset = item["update_id"] + 1
                    message = item.get("message")
                    if message and message.get("text"):
                        chat_id = message["chat"]["id"]
                        text = message["text"]

                        answer = get_response(text)

                        requests.post(
                            f"{base_url}/sendMessage",
                            json={"chat_id": chat_id, "text": answer},
                            timeout=15,
                        )
        except Exception as e:
            print(f"Telegram error: {e}")
            time.sleep(5)


app = Flask(__name__)


@app.route("/")
@app.route("/health")
def health():
    return "Bot is running", 200


def start_background_bot() -> None:
    bot_thread = Thread(target=poll_telegram, daemon=True)
    bot_thread.start()


start_background_bot()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)
