
from app import db
from datetime import datetime


class Auditoria(db.Model):
    __tablename__ = "auditoria"

    id = db.Column(db.Integer, primary_key=True)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    accion = db.Column(
        db.String(100),
        nullable=False
    )

    entidad = db.Column(
        db.String(100),
        nullable=False
    )

    entidad_id = db.Column(
        db.Integer,
        nullable=False
    )

    usuario = db.relationship("Usuario")
