
from src.extensions import db



class AttachmentInfo(db.Model):
    __tablename__ = 'attachment_info'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String)
    description = db.Column(db.String)

    contract_id = db.Column(db.BigInteger, db.ForeignKey('contract.id', name='CONTRACT_ID_FK'))
    contract = db.relationship('Contract', backref=db.backref('attachments', lazy=True))