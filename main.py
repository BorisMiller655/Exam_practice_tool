# from sdamgia import SdamGIA
#
# sdamgia = SdamGIA()
#
#
# def print_hi():
#     subject = 'math'
#     id = '1001'
#     response = sdamgia.get_problem_by_id(subject, id)
#     print(response)
#
#
# # Press the green button in the gutter to run the script.
# if __name__ == '__main__':
#     print_hi()
#
# # See PyCharm help at https://www.jetbrains.com/help/pycharm/
from fastapi import FastAPI
from data import db_session

db_session.global_init("db/blogs.db") # Инициализация бд

app = FastAPI()

@app.get("/tasks/{subject}/{taskid}")
async def get_task(subject: str, taskid: int):
    pass
    #In the future request to db
