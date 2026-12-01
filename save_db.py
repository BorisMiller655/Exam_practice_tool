from data import db_session
from data.tasks import Task
db_session.global_init("db/blogs.db")  # Укажите ваш путь к файлу БД
db_sess = db_session.create_session()
def save_db(task, id):
    new_task = Task()
    new_task.task = task
    new_task.qid = id
    new_task.frameHtml = task.get('frame_html', None)
    new_task.theme = task['theme']
    new_task.sub = task['sub']
    new_task.exam = task['exam']
    new_task.kim_number = task['kim_number']
    db_sess.add(new_task)
    db_sess.commit()
    return True