
from app import db


class DetalleVenta(db.Model):
    __tablename__ = "detalles_venta"

    id = db.Column(db.Integer, primary_key=True)

    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        nullable=False
    )

    producto_id = db.Column(
        db.Integer,
        db.ForeignKey("productos.id"),
        nullable=False
    )

    nombre_producto = db.Column(db.String(150), nullable=True)
    codigo_producto = db.Column(db.String(50), nullable=True)

    cantidad = db.Column(
        db.Integer,
        nullable=False
    )

    precio_unitario = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    descuento = db.Column(
        db.Numeric(10, 2),
        default=0,
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    venta = db.relationship(
        "Venta",
        backref="detalles"
    )

    producto = db.relationship("Producto")
