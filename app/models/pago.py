
from app import db
from datetime import datetime


class Pago(db.Model):
    __tablename__ = "pagos"

    id = db.Column(db.Integer, primary_key=True)

    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        unique=True,
        nullable=False
    )

    metodo_pago = db.Column(
        db.String(30),
        nullable=False
    )

    importe = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    venta = db.relationship(
        "Venta",
        backref=db.backref("pago", uselist=False)
    )
