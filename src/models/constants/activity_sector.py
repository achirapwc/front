
from src.extensions import db

class ActivitySector(db.Model):
    __tablename__ = 'activity_sector'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    code = db.Column(db.String, nullable=True)
    level = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String, nullable=True)

    def __init__(self, id=None, code=None, level=None, description=None):
        if id is not None:
            self.id = id
        self.code = code
        self.level = level
        self.description = description
