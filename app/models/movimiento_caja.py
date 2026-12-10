from app import db
from datetime import datetime


class MovimientoCaja(db.Model):
    __tablename__ = "movimientos_caja"

    id = db.Column(
        db.Integer,
        primary_key=True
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

    tipo = db.Column(
        db.String(20),
        nullable=False
    )

    concepto = db.Column(
        db.String(255),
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

    sesion_caja = db.relationship(
        "SesionCaja",
        backref="movimientos"
    )

    usuario = db.relationship(
        "Usuario"
    )