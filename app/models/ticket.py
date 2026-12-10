
from app import db
from datetime import datetime


class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)

    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        unique=True,
        nullable=False
    )

    numero = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    fecha_emision = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    venta = db.relationship(
        "Venta",
        backref=db.backref("ticket", uselist=False)
    )

