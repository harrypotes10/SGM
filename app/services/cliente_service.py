from datetime import date, datetime, time, timedelta
from sqlalchemy.exc import IntegrityError
from app.models.cliente import Cliente
from app.repositories.cliente_repository import ClienteRepository


def intervalo_fechas(inicio, fin):
    """Fechas UTC inclusivas; límite superior exclusivo del día siguiente."""
    try:
        a, b = date.fromisoformat(inicio), date.fromisoformat(fin)
        if a.isoformat() != inicio or b.isoformat() != fin or a > b:
            raise ValueError()
        return datetime.combine(a, time.min), datetime.combine(b + timedelta(days=1), time.min)
    except (TypeError, ValueError, OverflowError):
        raise ValueError('Indique fechas YYYY-MM-DD con inicio <= fin') from None


class ClienteService:
    @staticmethod
    def obtener_todos():
        return ClienteRepository.obtener_todos()

    @staticmethod
    def obtener_por_id(cliente_id):
        cliente = ClienteRepository.obtener_por_id(cliente_id)
        if cliente is None:
            raise LookupError('Cliente no encontrado')
        return cliente

    @staticmethod
    def crear(datos):
        valores = {}
        for campo, limite in {'nombre': 150, 'identificacion': 20, 'telefono': 20,
                              'correo': 120, 'direccion': 255}.items():
            valor = datos.get(campo)
            if valor is not None and not isinstance(valor, str):
                raise ValueError(f'{campo} debe ser texto')
            valor = valor.strip() if valor else None
            if campo in ('nombre', 'identificacion') and not valor:
                raise ValueError(f'{campo} es obligatorio')
            if valor and len(valor) > limite:
                raise ValueError(f'{campo} supera {limite} caracteres')
            valores[campo] = valor or None
        if ClienteRepository.obtener_por_identificacion(valores['identificacion']):
            raise FileExistsError('La identificación ya está registrada')
        try:
            return ClienteRepository.guardar(Cliente(**valores, estado=True))
        except IntegrityError as exc:
            raise FileExistsError('Conflicto al registrar identificación') from exc

    @staticmethod
    def historial(cliente_id, inicio, fin):
        ClienteService.obtener_por_id(cliente_id)
        a, b = intervalo_fechas(inicio, fin)
        return ClienteRepository.historial(cliente_id, a, b)
