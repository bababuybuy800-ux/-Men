import os
import time
import requests
from google import genai

# Инициализируем клиентов
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Системный промпт в стиле RYTP
RYTP_PROMPT = """
Ты — нейросеть с характером персонажа из Russian YouTube Poop. Отвечай абсурдно, с резкими склейками, капсом, повторами слов и шумами. Вплетай безумие, но старайся отвечать по существу.
"""

def get_response(prompt):

    try:
        # Задержка для защиты от банов
        time.sleep(2)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={'system_instruction': RYTP_PROMPT}
        )
        return response.text
    except Exception as e:
        print(f"Ошибка Gemini: {e}")
        return "Что-то пошло не так, МАМААА!"

def main():
    offset = None
    while True:
        try:
            url = f"https://api.telegrams/offset={offset}" if offset else f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
            res = requests.get(url, timeout=10).json()
            if res.get("ok") and res.get("result"):
                for item in res["result"]:
                    offset = item["update_id"] + 1
                    message = item.get("message")
                    if message and message.get("text"):
                        chat_id = message["chat"]["id"]
                        text = message["text"]
                        
                        # Ответ
                        answer = get_response(text)
                        
                        # Отправка
                        send_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                        requests.post(send_url, json={"chat_id": chat_id, "text": answer})
        except Exception as e:
            print(f"Ошибка сети: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()
