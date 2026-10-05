import requests


# id предметов
proj_oge = {
    "МАТ": "DE0E276E497AB3784C3FC4CC20248DC0"
}
proj_ege = {
    "МАТП": "E040A72A1A3DABA14C90C97E0B6EE7DC"
}

# Функция для запросов к банку ФИПИ
def request(exam, proj):
    url = f"https://{exam}.fipi.ru/bank/index.php?proj={proj}"
    try:
        res = requests.get(url, verify=False)
    except Exception as e:
        return f"Something went wrong.\n{e}"
    return res.text

# Парсинг HTML банка ФИПИ
def parse():
    pass


def start_parse():
    proj = None
    for exam in "oge", "ege":
        if exam == "oge":
            proj = proj_oge
        else:
            proj = proj_ege
        for sub in proj.keys():
            res = request(exam, proj[sub])
            print(res)

