import requests
from bs4 import BeautifulSoup
import asyncio

# id предметов
proj_oge = {
    "МАТ": "DE0E276E497AB3784C3FC4CC20248DC0"
}
proj_ege = {
    "МАТ": "E040A72A1A3DABA14C90C97E0B6EE7DC"
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


# Функция для запросов к банку ФИПИ
async def request(exam, proj):
    i = 0
    its_all = False
    tasks = {}


    def parse(html):
        nonlocal its_all
        soup = BeautifulSoup(html, "html.parser")
        tasks_div = soup.select("div.qblock")
        add_inf = None
        if tasks_div: # Если задания не кончились
            for div in tasks_div: # Перебираем их
                id = str(div.get('id'))
                if id not in tasks.keys():  # Если задание ещё не было записано ранее
                    question_p = None # Засовываем туда все классы заданий
                    final_url = None # url для фото
                    if div.find("p", class_="MsoNormalCxSpMiddle") is not None:
                        question_p = div.find('p', class_='MsoNormalCxSpMiddle')
                        if len(div.find_all('script')) == 1:  #если длина равна 1 значит там задание с таблицой
                            #print(div)
                            pass
                        else:
                            photo_script = div.find_all('script')[1]
                            final_url = photo_script.string[15:-3]
                    elif div.find('p', class_='MsoNormal') is not None:
                        question_p = div.find('p', class_='MsoNormal')
                    elif div.find('p', class_='Basis') is not None:
                        question_p = div.find('p', class_='Basis')

                    if question_p is not None and question_p != "": # Если успешно получили p задания
                        task_text = question_p.get_text(strip=True, separator=" ")
                        variants = get_answer_variants(div)
                        print(variants, id)
                        if exam == "oge": # Определяем предмет
                            key = next(key for key, value in proj_oge.items() if value == proj)
                        else:
                            key = next(key for key, value in proj_ege.items() if value == proj)
                        if final_url is not None: # если ссылка на фото была добавлена
                            tasks[id] = {f"{key}-{exam}": task_text, "photo": final_url}
                        else:
                            tasks[id] = {f"{key}-{exam}": task_text} # Сохраняем в словарь
                    else:
                        break
                else:
                    its_all = True # Заканчиваем запись заданий
                    break
        else:
            its_all = True # Заканчиваем запись заданий


    while not its_all:
        url = f"https://{exam}.fipi.ru/bank/questions.php?proj={proj}&pagesize=100&page={i}"
        try:
            await asyncio.sleep(10)
            res = requests.get(url, verify=False, headers=headers)
            parse(res.text)
            print(len(tasks.keys()))
        except Exception as e:
            return f"Something went wrong.\n{e}"
        i += 1
    return tasks


async def start_parse():
    for exam in "oge", "ege":
        if exam == "oge":
            proj = proj_oge
        else:
            proj = proj_ege
        for sub in proj.keys():
            tasks_parsed = await request(exam, proj[sub])
            #print(tasks_parsed)

# Получение вариантов ответа
def get_answer_variants(div):
    table = div.select_one("table.submit-outblock")  # Получаем таблицу с вариантами
    string = table.select_one('tr td.varinats-block') # Сужаемся до строки с вариантами
    variants = string.find_all('p', class_='MsoNormal') # Получаем варианты
    if variants is None or len(variants) == 0:
        return "input"       # Если не нашли варианты значит это задание их не имеет
    return variants



def get_theme(soup, id):
    div = soup.find_all(f"div", id=f'i{id[1:]}')[1]
    div_info = div.find('div', class_="task-info-content")
    theme = div_info.find('td.param-row.div')
    return theme



asyncio.run(start_parse())
