
from app.models.proveedor import Proveedor
from app.repositories.proveedor_repository import ProveedorRepository


class ProveedorService:

    @staticmethod
    def obtener_todos():
        return ProveedorRepository.obtener_todos()

    @staticmethod
    def obtener_por_id(proveedor_id):
        proveedor = ProveedorRepository.obtener_por_id(proveedor_id)

        if proveedor is None:
            raise ValueError("Proveedor no encontrado")

        return proveedor

    @staticmethod
    def crear(datos):
        nombre = datos.get("nombre")
        ruc = datos.get("ruc")

        if not nombre or not nombre.strip():
            raise ValueError("El nombre es obligatorio")

        if not ruc or not ruc.strip():
            raise ValueError("El RUC es obligatorio")

        ruc = ruc.strip()

        if len(ruc) != 13 or not ruc.isdigit():
            raise ValueError("El RUC debe tener 13 digitos")

        if ProveedorRepository.obtener_por_ruc(ruc):
            raise ValueError("Ya existe un proveedor con ese RUC")

        proveedor = Proveedor(
            nombre=nombre.strip(),
            ruc=ruc,
            telefono=datos.get("telefono"),
            correo=datos.get("correo"),
            direccion=datos.get("direccion"),
            estado=datos.get("estado", True)
        )

        return ProveedorRepository.guardar(proveedor)

    @staticmethod
    def actualizar(proveedor_id, datos):
        proveedor = ProveedorService.obtener_por_id(proveedor_id)

        if "nombre" in datos:
            nombre = datos["nombre"]

            if not nombre or not nombre.strip():
                raise ValueError("El nombre es obligatorio")

            proveedor.nombre = nombre.strip()

        if "ruc" in datos:
            ruc = datos["ruc"]

            if not ruc or not ruc.strip():
                raise ValueError("El RUC es obligatorio")

            ruc = ruc.strip()

            if len(ruc) != 13 or not ruc.isdigit():
                raise ValueError("El RUC debe tener 13 digitos")

            existente = ProveedorRepository.obtener_por_ruc(ruc)

            if existente and existente.id != proveedor.id:
                raise ValueError("El RUC ya pertenece a otro proveedor")

            proveedor.ruc = ruc

        if "telefono" in datos:
            proveedor.telefono = datos["telefono"]

        if "correo" in datos:
            proveedor.correo = datos["correo"]

        if "direccion" in datos:
            proveedor.direccion = datos["direccion"]

        if "estado" in datos:
            proveedor.estado = datos["estado"]

        return ProveedorRepository.guardar(proveedor)

    @staticmethod
    def cambiar_estado(proveedor_id, estado):
        proveedor = ProveedorService.obtener_por_id(proveedor_id)

        if not isinstance(estado, bool):
            raise ValueError("El estado debe ser verdadero o falso")

        proveedor.estado = estado

        return ProveedorRepository.guardar(proveedor)

    @staticmethod
    def eliminar(proveedor_id):
        proveedor = ProveedorService.obtener_por_id(proveedor_id)

        ProveedorRepository.eliminar(proveedor)

        return True
