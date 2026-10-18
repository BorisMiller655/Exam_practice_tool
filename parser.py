import requests
from bs4 import BeautifulSoup, NavigableString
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
                    answers = get_answer_variants(div)
                    theme = get_theme(soup, id)
                    conditions = get_conditions(div)
                    tasks[id[1:]] = {"condition": conditions, "theme": theme, "answers": answers}
                else:
                    its_all = True # Заканчиваем запись заданий
                    break
        else:
            its_all = True # Заканчиваем запись заданий


    while not its_all:
        url = f"https://{exam}.fipi.ru/bank/questions.php?proj={proj}&pagesize=100&page={i}"
        # try:
        await asyncio.sleep(10)
        res = requests.get(url, verify=False, headers=headers)
        parse(res.text)
        print(len(tasks.keys()))
        # except Exception as e:
        #     print(e)
        #     return f"Something went wrong.\n{e}"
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
    result = parse_html_string(string)
    # if variants is None or len(variants) == 0:
    #     return "input"       # Если не нашли варианты значит это задание их не имеет
    return result



def get_theme(soup, id):
    div = soup.find(f"div", id=f'i{id[1:]}')
    div_info = div.find('div', class_="task-info-content")
    theme = div_info.select_one('tr td.param-row div').text
    return theme


def get_conditions(div):
    condition = div.find("td", class_="cell_0")
    i = 0
    result = parse_html_string(condition)
    return result


def parse_html_string(condition):
    i = 0
    scripts = condition.find_all('script') # Находим скрипты
    result = ""
    urls = []


    # Получаем ссылки картинок
    for script in scripts:
        script_code = script.string  # Конвертация кода в строку
        call_signature = "ShowPictureQ("  # Сигнатура для поиска в строке
        start_idx = script_code.find(call_signature) + len(call_signature)  # Начальный индекс вызова функции
        end_idx = script_code.find(")", start_idx)  # Конечный индекс
        args_string = script_code[start_idx:end_idx]  # Делаем срез
        args_list = args_string.split(",")
        urls.append(args_list[0].strip().strip("'\""))  # Достаём первый аргумент функции(адрес картинки)


    for child in condition.descendants:
        # 1. Если это кусочек текста
        if isinstance(child, NavigableString):
            # Проверяем, что этот текст — не внутренности тега <script>
            if child.parent.name != 'script':
                text = str(child)
                if text:
                    result += text

        # 2. Если это тег скрипта, вытаскиваем картинку
        elif child.name == 'script':
            result += urls[i]
            i += 1
    return result


asyncio.run(start_parse())
