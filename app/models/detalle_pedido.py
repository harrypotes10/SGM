
from app import db


class DetallePedido(db.Model):
    __tablename__ = "detalles_pedido"

    id = db.Column(db.Integer, primary_key=True)

    pedido_id = db.Column(
        db.Integer,
        db.ForeignKey("pedidos.id"),
        nullable=False
    )

    producto_id = db.Column(
        db.Integer,
        db.ForeignKey("productos.id"),
        nullable=False
    )

    cantidad_solicitada = db.Column(
        db.Integer,
        nullable=False
    )

    cantidad_recibida = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    precio_unitario = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    pedido = db.relationship(
        "Pedido",
        backref="detalles"
    )

    producto = db.relationship("Producto")
