from src.extensions import db

class InterventionNature(db.Model):
    __tablename__ = 'intervention_nature'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String, nullable=True)

    def __init__(self, id=None, name=None):
        if id is not None:
            self.id = id
        self.name = name