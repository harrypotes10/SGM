
from app import db
from datetime import datetime


class Pedido(db.Model):
    __tablename__ = "pedidos"

    id = db.Column(db.Integer, primary_key=True)

    proveedor_id = db.Column(
        db.Integer,
        db.ForeignKey("proveedores.id"),
        nullable=False
    )

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    estado = db.Column(
        db.String(30),
        default="Pendiente",
        nullable=False
    )

    total = db.Column(
        db.Numeric(10, 2),
        default=0,
        nullable=False
    )

    proveedor = db.relationship("Proveedor", backref="pedidos")
