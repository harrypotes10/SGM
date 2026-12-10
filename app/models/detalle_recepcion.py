
from app import db


class DetalleRecepcion(db.Model):
    __tablename__ = "detalles_recepcion"

    id = db.Column(db.Integer, primary_key=True)

    cantidad = db.Column(
        db.Integer,
        nullable=False
    )

    ubicacion = db.Column(
        db.String(100),
        nullable=True
    )

    recepcion_id = db.Column(
        db.Integer,
        db.ForeignKey("recepciones.id"),
        nullable=False
    )

    detalle_pedido_id = db.Column(
        db.Integer,
        db.ForeignKey("detalles_pedido.id"),
        nullable=False
    )

    recepcion = db.relationship(
        "Recepcion",
        backref="detalles"
    )

    detalle_pedido = db.relationship("DetallePedido")
