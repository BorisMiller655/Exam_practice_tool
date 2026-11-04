import datetime
import sqlalchemy
from .db_session import SqlAlchemyBase


class Task(SqlAlchemyBase):
    __tablename__ = 'tasks'

    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    qid = sqlalchemy.Column(sqlalchemy.String)
    task = sqlalchemy.Column(sqlalchemy.JSON)
