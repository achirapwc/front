from sqlalchemy import Column, Integer, String
from src.extensions import db

class User(db.Model):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement = True)
    username = Column(String(50), nullable=False, index=True, unique = True)
    password = Column(String(255), nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, nombre='{self.username}')>"