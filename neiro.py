from google import genai
PROXY_URL = "https://geminiworker.timur2010rumit0102.workers.dev"
client = genai.Client(api_key="AQ.Ab8RN6L7MrBPW-9SeaTnH6nR3ayd9bp9u_uUBVfEQKyYj2nqvA",
                      http_options={'base_url': PROXY_URL})

interaction = client.interactions.create(
    model="gemini-3.8-flash",
    input="Реши с объяснением ответ дай в виде json где ключ состоит из уникального id для этого задания -1 если это задача из ОГЭ то след цифра 0 иначе 1 далее код предмета просто напиши первые три буквы названия например Химия-ХИМ а значение в этом словаре это решение задачи При смешивании первого раствора соли, концентрация которого 40%, и второго раствора этой же соли, концентрация которого 48%, получился раствор с концентрацией 42%. В каком отношении были взяты первый и второй растворы?"
)

print(interaction.output_text)