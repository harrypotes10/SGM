
from app import db


class Configuracion(db.Model):
    __tablename__ = "configuracion"

    id = db.Column(db.Integer, primary_key=True)

    moneda = db.Column(
        db.String(10),
        default="USD",
        nullable=False
    )

    nombre_comercial = db.Column(
        db.String(150),
        nullable=False
    )

    datos_comerciales = db.Column(
        db.String(255)
    )
