from google import genai
from dotenv import load_dotenv
import os


load_dotenv()
PROXY_URL = os.getenv("PROXY_URL")
API_KEY = os.getenv("API_GEMINI")
client = genai.Client(api_key=API_KEY,
                      http_options={'base_url': PROXY_URL})
def solve_task(tasks, img=False):
    if not img:
        interaction = client.interactions.create(
            model="gemini-3.8-flash",
            input="Реши с объяснением ответ дай в виде json где ключ состоит из уникального id для этого задания -1 если это задача из ОГЭ то след цифра 0 иначе 1 далее код предмета просто напиши первые три буквы названия например Химия-ХИМ а значение в этом словаре это решение задачи При смешивании первого раствора соли, концентрация которого 40%, и второго раствора этой же соли, концентрация которого 48%, получился раствор с концентрацией 42%. В каком отношении были взяты первый и второй растворы?"
        )
    print(interaction.output_text)