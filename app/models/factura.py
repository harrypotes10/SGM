
from app import db
from datetime import datetime


class Factura(db.Model):
    __tablename__ = "facturas"

    id = db.Column(db.Integer, primary_key=True)

    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        unique=True,
        nullable=False
    )

    numero_factura = db.Column(
        db.String(30),
        unique=True,
        nullable=True
    )

    identificador_externo = db.Column(
        db.String(100),
        unique=True,
        nullable=True
    )

    estado = db.Column(
        db.String(30),
        default="Pendiente",
        nullable=False
    )

    fecha_emision = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    venta = db.relationship(
        "Venta",
        backref=db.backref("factura", uselist=False)
    )
