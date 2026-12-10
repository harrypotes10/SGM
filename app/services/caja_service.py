
from decimal import Decimal, InvalidOperation
from datetime import datetime

from app.models.sesion_caja import SesionCaja
from app.models.movimiento_caja import MovimientoCaja
from app.models.usuario import Usuario
from app.repositories.caja_repository import CajaRepository


class CajaService:

    @staticmethod
    def obtener_sesiones():
        return CajaRepository.obtener_sesiones()

    @staticmethod
    def obtener_por_id(sesion_id):
        sesion = CajaRepository.obtener_sesion_por_id(sesion_id)

        if sesion is None:
            raise ValueError("Sesión de caja no encontrada")

        return sesion

    @staticmethod
    def obtener_movimientos(sesion_id):
        CajaService.obtener_por_id(sesion_id)
        return CajaRepository.obtener_movimientos(sesion_id)

    @staticmethod
    def _validar_usuario(usuario_id):
        usuario = Usuario.query.get(usuario_id)

        if usuario is None or not usuario.estado:
            raise ValueError("Usuario no encontrado o inactivo")

        return usuario

    @staticmethod
    def abrir(datos):

        usuario_id = datos.get("usuario_id")
        saldo_inicial = datos.get("saldo_inicial")

        if not isinstance(usuario_id, int) or isinstance(usuario_id, bool):
            raise ValueError("El usuario es obligatorio")

        CajaService._validar_usuario(usuario_id)

        try:
            saldo_inicial = Decimal(str(saldo_inicial))

            if not saldo_inicial.is_finite() or saldo_inicial < 0:
                raise ValueError()
        except (ValueError, TypeError, InvalidOperation):
            raise ValueError("El saldo inicial debe ser un valor válido y positivo")

        try:
            sesion_abierta = CajaRepository.obtener_sesion_abierta()

            if sesion_abierta is not None:
                raise ValueError("Ya existe una sesión de caja abierta")

            sesion = SesionCaja(
                usuario_apertura_id=usuario_id,
                saldo_inicial=saldo_inicial,
                estado="Abierta"
            )

            CajaRepository.agregar(sesion)
            CajaRepository.guardar()

            return sesion

        except Exception:
            CajaRepository.revertir()
            raise

    @staticmethod
    def registrar_movimiento(datos):

        sesion_id = datos.get("sesion_caja_id")
        usuario_id = datos.get("usuario_id")
        tipo = datos.get("tipo")
        concepto = datos.get("concepto")
        importe = datos.get("importe")

        sesion = CajaRepository.obtener_sesion_para_actualizar(sesion_id)

        if sesion is None:
            raise ValueError("Sesión de caja no encontrada")

        if sesion.estado != "Abierta":
            raise ValueError("No se pueden registrar movimientos en una caja cerrada")

        CajaService._validar_usuario(usuario_id)

        if tipo not in ["Ingreso", "Egreso"]:
            raise ValueError("El tipo debe ser Ingreso o Egreso")

        if not isinstance(concepto, str) or not concepto.strip():
            raise ValueError("El concepto es obligatorio")

        try:
            importe = Decimal(str(importe))

            if not importe.is_finite() or importe <= 0:
                raise ValueError()
        except (ValueError, TypeError, InvalidOperation):
            raise ValueError("El importe debe ser mayor que cero")

        try:
            if tipo == "Egreso":
                efectivo = sum((p.importe for p in CajaRepository.obtener_pagos_efectivo(sesion_id)), Decimal("0.00"))
                movimientos = CajaRepository.obtener_movimientos(sesion_id)
                ingresos = sum((m.importe for m in movimientos if m.tipo == "Ingreso"), Decimal("0.00"))
                egresos = sum((m.importe for m in movimientos if m.tipo == "Egreso"), Decimal("0.00"))
                if importe > sesion.saldo_inicial + efectivo + ingresos - egresos:
                    raise ValueError("Efectivo insuficiente para el egreso")

            movimiento = MovimientoCaja(
                sesion_caja_id=sesion_id,
                usuario_id=usuario_id,
                tipo=tipo,
                concepto=concepto.strip(),
                importe=importe
            )

            CajaRepository.agregar(movimiento)
            CajaRepository.guardar()

            return movimiento

        except Exception:
            CajaRepository.revertir()
            raise

    @staticmethod
    def cerrar(datos):

        sesion_id = datos.get("sesion_caja_id")
        usuario_id = datos.get("usuario_id")
        saldo_contado = datos.get("saldo_contado")

        sesion = CajaRepository.obtener_sesion_para_actualizar(sesion_id)

        if sesion is None:
            raise ValueError("Sesión de caja no encontrada")

        if sesion.estado != "Abierta":
            raise ValueError("La sesión de caja ya está cerrada")

        CajaService._validar_usuario(usuario_id)

        try:
            saldo_contado = Decimal(str(saldo_contado))

            if not saldo_contado.is_finite() or saldo_contado < 0:
                raise ValueError()
        except (ValueError, TypeError, InvalidOperation):
            raise ValueError("El saldo contado debe ser un valor válido y positivo")

        try:
            pagos_efectivo = CajaRepository.obtener_pagos_efectivo(
                sesion_id
            )

            total_efectivo = sum(
                (Decimal(str(pago.importe)) for pago in pagos_efectivo),
                Decimal("0.00")
            )

            movimientos = CajaRepository.obtener_movimientos(sesion_id)

            ingresos = sum(
                (
                    Decimal(str(m.importe))
                    for m in movimientos
                    if m.tipo == "Ingreso"
                ),
                Decimal("0.00")
            )

            egresos = sum(
                (
                    Decimal(str(m.importe))
                    for m in movimientos
                    if m.tipo == "Egreso"
                ),
                Decimal("0.00")
            )

            saldo_esperado = (
                Decimal(str(sesion.saldo_inicial))
                + total_efectivo
                + ingresos
                - egresos
            )

            sesion.usuario_cierre_id = usuario_id
            sesion.fecha_cierre = datetime.utcnow()
            sesion.saldo_esperado = saldo_esperado
            sesion.saldo_contado = saldo_contado
            sesion.diferencia = saldo_contado - saldo_esperado
            sesion.estado = "Cerrada"

            CajaRepository.guardar()

            return sesion

        except Exception:
            CajaRepository.revertir()
            raise
