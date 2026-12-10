
from app import db
from datetime import datetime


class SesionCaja(db.Model):
    __tablename__ = "sesiones_caja"

    id = db.Column(db.Integer, primary_key=True)

    usuario_apertura_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    usuario_cierre_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=True
    )

    fecha_apertura = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    fecha_cierre = db.Column(
        db.DateTime,
        nullable=True
    )

    saldo_inicial = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    saldo_esperado = db.Column(
        db.Numeric(10, 2),
        nullable=True
    )

    saldo_contado = db.Column(
        db.Numeric(10, 2),
        nullable=True
    )

    diferencia = db.Column(
        db.Numeric(10, 2),
        nullable=True
    )

    estado = db.Column(
        db.String(20),
        default="Abierta",
        nullable=False
    )

    usuario_apertura = db.relationship(
        "Usuario",
        foreign_keys=[usuario_apertura_id]
    )

    usuario_cierre = db.relationship(
        "Usuario",
        foreign_keys=[usuario_cierre_id]
    )
