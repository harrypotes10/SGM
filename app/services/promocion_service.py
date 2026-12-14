
from app import db
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from app.models.promocion import Promocion
from app.models.producto import Producto
from app.repositories.promocion_repository import PromocionRepository


class PromocionService:

    @staticmethod
    def obtener_todas():
        return PromocionRepository.obtener_todas()

    @staticmethod
    def obtener_por_id(promocion_id):
        promocion = PromocionRepository.obtener_por_id(promocion_id)

        if promocion is None:
            raise ValueError("Promoción no encontrada")

        return promocion

    @staticmethod
    def crear(datos):
        nombre = datos.get("nombre")
        producto_id = datos.get("producto_id")
        porcentaje = datos.get("porcentaje_descuento")
        fecha_inicio = datos.get("fecha_inicio")
        fecha_fin = datos.get("fecha_fin")

        if not nombre or not nombre.strip():
            raise ValueError("El nombre de la promoción es obligatorio")

        if not isinstance(producto_id, int) or isinstance(producto_id, bool):
            raise ValueError("El producto es obligatorio")

        producto = Producto.query.get(producto_id)

        if producto is None or not producto.estado:
            raise ValueError("Producto no encontrado o inactivo")

        if porcentaje is None:
            raise ValueError("El porcentaje de descuento es obligatorio")

        try:
            porcentaje = Decimal(str(porcentaje))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError("El porcentaje debe ser numérico")

        if not porcentaje.is_finite() or porcentaje < 0 or porcentaje > 100:
            raise ValueError("El descuento debe estar entre 0 y 100")

        if fecha_inicio is None or fecha_fin is None:
            raise ValueError("Las fechas de inicio y fin son obligatorias")

        fechas = []
        for fecha in (fecha_inicio, fecha_fin):
            if isinstance(fecha, str):
                try:
                    fecha = datetime.fromisoformat(fecha.replace("Z", "+00:00"))
                except ValueError:
                    raise ValueError("Las fechas de vigencia deben tener formato ISO válido")
            if not isinstance(fecha, datetime):
                raise ValueError("Las fechas de vigencia deben ser fechas válidas")
            if fecha.tzinfo is not None:
                fecha = fecha.astimezone(timezone.utc).replace(tzinfo=None)
            fechas.append(fecha)

        fecha_inicio, fecha_fin = fechas

        if fecha_inicio >= fecha_fin:
            raise ValueError("La fecha de fin debe ser posterior a la de inicio")

        promocion = Promocion(
            nombre=nombre.strip(),
            descripcion=datos.get("descripcion"),
            producto_id=producto_id,
            porcentaje_descuento=porcentaje,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            estado=True
        )

        try:
            PromocionRepository.agregar(promocion)
            PromocionRepository.guardar()
            return promocion

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def cambiar_estado(promocion_id, estado):
        promocion = PromocionService.obtener_por_id(promocion_id)

        if not isinstance(estado, bool):
            raise ValueError("El estado debe ser verdadero o falso")

        try:
            promocion.estado = estado
            PromocionRepository.guardar()
            return promocion

        except Exception:
            db.session.rollback()
            raise
