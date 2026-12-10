
from app import db


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(
        db.String(150),
        nullable=False
    )

    identificacion = db.Column(
        db.String(20),
        unique=True
    )

    telefono = db.Column(
        db.String(20)
    )

    correo = db.Column(
        db.String(120)
    )

    direccion = db.Column(
        db.String(255)
    )

    estado = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )
