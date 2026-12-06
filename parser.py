import requests
from bs4 import BeautifulSoup, NavigableString, Tag
import asyncio
from neiro import solve_task

# id предметов
proj_oge = {
    #"МАТ": "DE0E276E497AB3784C3FC4CC20248DC0", # 3884 YES
    "ФИЗ": "B24AFED7DE6AB5BC461219556CCA4F9B", # 1506 YES
    "ИНФ": "74676951F093A0754D74F2D6E7955F06" # 1585 YES
}
proj_ege = {
    "МАТ": "E040A72A1A3DABA14C90C97E0B6EE7DC", # 7953
    "ПМА": "AC437B34557F88EA4115D2F374B0A07B", # 1148 YES
    "ФИЗ": "BA1F39653304A5B041B656915DC36B38", #  2344 YES
    "ИНФ": "B9ACA5BBB2E19E434CD6BEC25284C67F" # 2475 YES
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


# Функция для запросов к банку ФИПИ
async def request(exam, proj, sub):
    i = 0
    its_all = False
    tasks = {}

    def parse(html):
        nonlocal its_all
        frame_html = None
        frame_text = None
        soup = BeautifulSoup(html, "html.parser")
        tasks_div = soup.select("div.qblock")
        if tasks_div: # Если задания не кончились
            for div in tasks_div: # Перебираем их
                id = str(div.get('id'))
                if id == 'None':
                    script_tag = div.select_one("script").string
                    parts = script_tag.split("files_abs_location='")
                    path = parts[1].split("'")[0]
                    full_path = f"https://{exam}.fipi.ru/{path}"
                    response = requests.get(full_path, verify=False, headers=headers)
                    response.encoding = 'windows-1251'
                    html_content = response.text
                    soup2 = BeautifulSoup(html_content, 'html.parser')
                    text, urls = parse_html_string(soup2, 'ShowPicture(')
                    frame_text =[text, urls]
                    new_script = soup2.new_tag('script', language='javascript')
                    new_script.string = f"""function ShowPicture(s) {{document.write('<IMG SRC="{full_path}" ALIGN=absmiddle border=0>)'}}"""
                    if soup2.body:
                        soup2.body.append(new_script)
                    else:
                        soup2.append(new_script)
                    # Итоговый результат в виде строки
                    frame_html = str(soup2)
                    continue
                if id[1:] not in tasks.keys():  # Если задание ещё не было записано ранее
                    answers, urls2 = get_answer_variants(div)
                    theme = get_theme(soup, id)
                    conditions, urls = get_conditions(div)
                    tasks[id[1:]] = {"condition": conditions, "theme": theme,
                                     "answers": {'answers': answers, 'img': urls2}, 'img': urls, 'exam': exam, 'sub': sub}
                    if frame_html is not None and frame_text is not None:

                        tasks[id[1:]] = {"condition": conditions, "theme": theme, "answers": {'answers': answers,
                                        'img': urls2}, 'frame_html': frame_html, 'frame_text': frame_text, 'exam': exam, 'sub': sub, 'img': urls}
                        frame_html = None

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
        except Exception as e:
            print(e)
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
            tasks_parsed = await request(exam, proj[sub], sub)
            result = solve_task(tasks_parsed)
            print("ВСЁ")

# Получение вариантов ответа
def get_answer_variants(div):
    try:
        table = div.select_one("table.submit-outblock")# Получаем таблицу с вариантами
        string = table.select_one('tr td.varinats-block') # Сужаемся до строки с вариантами
        result, urls = parse_html_string(string, "ShowPictureQ(")
        return result, urls
    except Exception as e:
        print(e)


def get_theme(soup, id):
    div = soup.find(f"div", id=f'i{id[1:]}')
    try:
        div_info = div.find('div', class_="task-info-content")
        theme = div_info.select_one('tr td.param-row div').text
        return theme
    except Exception as e:
        print(e, id, soup)


def get_conditions(div):
    condition = div.find("td", class_="cell_0")
    result, urls = parse_html_string(condition, "ShowPictureQ(")
    urls.append(parse_html_string(condition, "ShowPictureQ2WH("))
    return result, urls


def parse_html_string(condition, picture):
    i = 0
    scripts = condition.find_all('script') # Находим скрипты
    result = ""
    urls = []


    # Получаем ссылки картинок
    for script in scripts:
        script_code = script.string  # Конвертация кода в строку
        call_signature = picture  # Сигнатура для поиска в строке
        start_idx = script_code.find(call_signature) + len(call_signature)  # Начальный индекс вызова функции
        end_idx = script_code.find(")", start_idx)  # Конечный индекс
        args_string = script_code[start_idx:end_idx]  # Делаем срез
        args_list = args_string.split(",")
        urls.append(args_list[0].strip().strip("'\""))  # Достаём первый аргумент функции(адрес картинки)

    current_math_parent = None

    for child in condition.descendants:
        if current_math_parent:
            # Проверяем, вышли ли мы из него. Если child — это все еще потомок MathML, пропускаем
            if child in current_math_parent.descendants:
                continue
            else:
                current_math_parent = None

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
        # 3. Если это мат. символ
        elif child.name.startswith('m:') or child.name == 'math':
            # Запоминаем его, чтобы пропустить его содержимое на следующих итерациях
            current_math_parent = child
            # Обрабатываем весь MathML целиком и добавляем в результат
            result += " " + parse_mathml(child) + " "

    return [result, urls]


def parse_mathml(math_tag):
    # Убираем префиксы пространства имен (m:math -> math)
    tag_name = math_tag.name.split(':')[-1] if ':' in math_tag.name else math_tag.name

    if tag_name == 'mfrac':
        # Дробь: берем числитель и знаменатель
        children = [c for c in math_tag.children if isinstance(c, Tag)]
        if len(children) == 2:
            return f"\\frac{{{parse_mathml(children[0])}}}{{{parse_mathml(children[1])}}}"

    elif tag_name == 'msqrt':
        # Квадратный корень
        content = "".join(parse_mathml(c) for c in math_tag.children if isinstance(c, Tag))
        return f"\\sqrt{{{content}}}"

    elif tag_name == 'mrow':
        # Строка элементов (инлайн-блок)
        return "".join(parse_mathml(c) for c in math_tag.children if isinstance(c, Tag))

    elif tag_name in ['mn', 'mo', 'mi']:
        # Числа, операторы и переменные — берем их чистый текст
        text = math_tag.get_text().strip()
        # Заменяем некоторые спецсимволы, если нужно (например, минус)
        if text == '−' or text == '&#x2212;':
            return '-'
        return text

    # Для всех остальных тегов (semantics, mstyle, math) просто идем глубже
    parts = []
    for child in math_tag.children:
        if isinstance(child, Tag):
            parts.append(parse_mathml(child))
        elif isinstance(child, NavigableString) and child.strip():
            parts.append(child.strip())
    return "".join(parts)


asyncio.run(start_parse())
