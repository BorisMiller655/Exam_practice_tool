import datetime
import sqlalchemy
from .db_session import SqlAlchemyBase


class Task(SqlAlchemyBase):
    __tablename__ = 'tasks'

    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    qid = sqlalchemy.Column(sqlalchemy.String)
    frameHtml = sqlalchemy.Column(sqlalchemy.String)
    exam = sqlalchemy.Column(sqlalchemy.String)
    sub = sqlalchemy.Column(sqlalchemy.String)
    theme = sqlalchemy.Column(sqlalchemy.String)
    task = sqlalchemy.Column(sqlalchemy.JSON)
    kim_number = sqlalchemy.Column(sqlalchemy.String)
