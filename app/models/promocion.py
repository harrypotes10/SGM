
from app import db
from datetime import datetime


class Promocion(db.Model):
    __tablename__ = "promociones"

    id = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(
        db.String(150),
        nullable=False
    )

    descripcion = db.Column(
        db.String(255)
    )

    producto_id = db.Column(
        db.Integer,
        db.ForeignKey("productos.id"),
        nullable=False
    )

    porcentaje_descuento = db.Column(
        db.Numeric(5, 2),
        nullable=False
    )

    fecha_inicio = db.Column(
        db.DateTime,
        nullable=False
    )

    fecha_fin = db.Column(
        db.DateTime,
        nullable=False
    )

    estado = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    producto = db.relationship("Producto")
