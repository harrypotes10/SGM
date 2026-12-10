# SGM — Sistema de Gestión de Minimercado
Universidad Politécnica Salesiana | Ingeniería de Software | Grupo 01

Integrantes: Moreno Isaac y Harry Potes. Backend académico de una sucursal, basado en SRS T02.01 y SDD T02.02. Monolito modular por capas: `controllers` (HTTP/Swagger), `services` (reglas), `repositories` (persistencia), `models` (entidades SQLAlchemy). Flask, Flask-RESTX, PostgreSQL y Alembic. No es un sistema listo para producción.

## Ejecución local (Windows PowerShell)
1. Instalar Python 3.12 y PostgreSQL. Crear una base de desarrollo vacía y un usuario con permisos sobre ella; no usar datos reales.
2. Desde la raíz del repositorio:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```
3. Editar `.env` con valores locales. No publicar ese archivo. No repetir `Copy-Item` si ya existe.
4. Aplicar migraciones existentes y arrancar:
   ```powershell
   .\.venv\Scripts\python.exe -m flask --app run:app db upgrade
   .\.venv\Scripts\python.exe run.py
   ```
5. Abrir `http://127.0.0.1:5000/swagger`. `GET /test-db` comprueba la conexión.

## Pruebas de los aportes
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Las pruebas automatizadas usan SQLite temporal en memoria, sin modificar PostgreSQL. Ejecutarlas también en el equipo del grupo y probar manualmente Swagger contra PostgreSQL; no prueban bloqueo concurrente ni migraciones PostgreSQL. Ver [guía y trazabilidad](docs/pruebas-y-trazabilidad.md).

## Servicios añadidos
- `POST /api/clientes/`, `GET /api/clientes/`, `GET /api/clientes/{cliente_id}`; `GET /api/clientes/{cliente_id}/historial?inicio=YYYY-MM-DD&fin=YYYY-MM-DD`.
- `GET /api/reportes/inventario`, `GET /api/reportes/ventas`, `GET /api/reportes/caja/{sesion_id}`, `GET /api/reportes/clientes-frecuentes`.
- `PATCH /api/inventario/productos/{producto_id}/categoria`.
- `GET /api/inventario/productos/{producto_id}/etiqueta.pdf`: descarga PDF Code 128 (RF-09, administrador y bodeguero). Instalar dependencias actualizadas.
- `GET /api/ventas/{venta_id}/ticket`: consulta del ticket numerado (RF-13).
- `POST /api/ventas/{venta_id}/factura` con `simulated_result` igual a `rechazada` o `autorizada`; `GET` en la misma ruta consulta el resultado (RF-14). Solo simulación local, sin validez fiscal. Un rechazo admite reintento; una autorización no se revierte.
- Caja: rechazo de egreso superior al efectivo disponible; cálculo basado en pagos confirmados.

## Autenticación y permisos (RNF-03)

- Crear el administrador local, si no existe, con `python -m scripts.crear_admin`.
- Iniciar sesión en `POST /api/auth/login` y en Swagger usar Authorize con `Bearer ` seguido del token. No publicar tokens ni contraseñas.
- Las operaciones de `/api/` requieren token, salvo el inicio de sesión. Las nuevas rutas deben incorporarse explícitamente en `app/authorization.py`.
- El administrador puede supervisar todas las operaciones actuales; los demás perfiles tienen permisos limitados.
- El cajero opera ventas, apertura/cierre y registro de clientes; puede consultar productos, promociones y caja. El historial de compras, ajustes de stock, ingresos/egresos y reportes son administrativos (RF-10, RF-18, RF-20, RF-21 a RF-24).
- El bodeguero gestiona proveedores, consulta inventario y registra recepciones. Puede generar etiquetas PDF. No puede ajustar existencias manualmente ni operar ventas/caja.
- En ventas, caja, ajustes y recepciones, el actor se obtiene del token. `usuario_id` es opcional por compatibilidad; si se envía y no coincide, se rechaza con 403.
- Sin token válido: 401. Con token válido y permiso insuficiente: 403. Swagger sigue accesible localmente para documentar la API. No exponer el servidor de desarrollo en Internet.

## Trabajo colaborativo
Consultar Issues y pull requests para los responsables reales, cambios y pruebas. Propuesta de reparto: Harry, módulos originales y revisión de integración; Isaac, clientes, reportes, pruebas de caja y documentación. Registrar contribuciones efectivas con commits propios, no atribuir trabajo ajeno. Declarar asistencia de IA según T02.03.

## Limitaciones de la versión
La API incorpora autenticación y autorización por operación. Todavía no expone registro de productos; tampoco asegura apertura de caja única ante concurrencia ni registra auditoría completa. Los permisos se aplican por rol, no por propiedad individual de cada venta o sesión de caja. Revisar además pedidos y recepción, pago informado, manejo de errores, seguridad y requisitos no funcionales. Los informes agrupan por nombre/categoría actuales; fechas en UTC por coherencia con el modelo existente. Las ventas anteriores a la migración de datos históricos de ticket muestran nombre/código actuales con una marca explícita; los importes siguen siendo históricos. La facturación usa el adaptador local (configuración FACTURACION_MODO=simulada), no conserva un historial separado de reintentos y no valida requisitos fiscales. No hay proveedor fiscal real, HTTPS ni mediciones de rendimiento/disponibilidad verificadas. Usar solo datos ficticios y entorno local hasta resolver seguridad. No afirmar cobertura total de la SRS.

## Documentación del proyecto

El desarrollo del Sistema de Gestión de Minimercado se fundamenta en los documentos elaborados durante las actividades T02.01 y T02.02 de la asignatura Ingeniería de Software.

| Documento | Descripción |
|---|---|
| [SRS - T02.01](docs/SRS-T02.01.pdf) | Especificación de los 24 requerimientos funcionales y 9 requerimientos no funcionales, incluyendo criterios de aceptación. |
| [SDD - T02.02](docs/SDD-T02.02.pdf) | Descripción de la arquitectura, decisiones de diseño, diagramas UML y modelo entidad-relación. |
| [Pruebas funcionales y trazabilidad](docs/pruebas-y-trazabilidad.md) | Matriz de trazabilidad, procedimientos de prueba, resultados obtenidos y declaración de uso de inteligencia artificial. |

La implementación utiliza una arquitectura por capas, organizada como un monolito modular, manteniendo la separación de responsabilidades entre modelos, repositorios, servicios y controladores.

Los requerimientos implementados y pendientes se gestionan mediante GitHub Issues, control de versiones y solicitudes de integración (Pull Requests).