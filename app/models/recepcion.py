
from app import db
from datetime import datetime


class Recepcion(db.Model):
    __tablename__ = "recepciones"

    id = db.Column(db.Integer, primary_key=True)

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    pedido_id = db.Column(
        db.Integer,
        db.ForeignKey("pedidos.id"),
        nullable=False
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    pedido = db.relationship("Pedido", backref="recepciones")
    usuario = db.relationship("Usuario")
