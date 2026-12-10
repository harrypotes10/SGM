
from app import db
from datetime import datetime


class Venta(db.Model):
    __tablename__ = "ventas"

    id = db.Column(db.Integer, primary_key=True)

    
    cliente_id = db.Column(
        db.Integer,
        db.ForeignKey("clientes.id"),
        nullable=True
    )
    sesion_caja_id = db.Column(
        db.Integer,
        db.ForeignKey("sesiones_caja.id"),
        nullable=False
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    descuento = db.Column(
        db.Numeric(10, 2),
        default=0,
        nullable=False
    )

    total = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    estado = db.Column(
        db.String(30),
        default="Confirmada",
        nullable=False
    )

    cliente = db.relationship("Cliente")
    usuario = db.relationship("Usuario")
    sesion_caja = db.relationship("SesionCaja")