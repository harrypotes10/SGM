# SGM — Sistema de Gestión de Minimercado

Universidad Politécnica Salesiana | Ingeniería de Software | Grupo 01  
Integrantes: Moreno Isaac y Harry Potes.  
Actividad T02.03 — Construcción de aplicación de software.

Backend académico para un minimercado de una sucursal, desarrollado a partir de la SRS (T02.01) y la SDD (T02.02). La aplicación expone servicios REST documentados mediante Swagger/OpenAPI. No es un sistema certificado para producción.

## Tecnologías y arquitectura

- Python 3.12, Flask y Flask-RESTX.
- PostgreSQL 17, SQLAlchemy, Flask-Migrate/Alembic y psycopg.
- ReportLab para etiquetas PDF con código de barras Code 128.
- Git/GitHub para tareas, contribuciones e integración; unittest para pruebas.

Monolito modular organizado por capas:

| Directorio | Responsabilidad |
|---|---|
| `app/controllers/` | Solicitudes HTTP, respuestas y documentación Swagger. |
| `app/services/` | Reglas de negocio, validaciones y coordinación de operaciones. |
| `app/repositories/` | Consultas y persistencia de datos. |
| `app/models/` | Entidades y relaciones SQLAlchemy. |
| `app/authorization.py` | Política de acceso por operación y rol. |
| `migrations/` | Evolución del esquema de base de datos. |
| `tests/` | Pruebas automatizadas del backend. |
| `docs/` | SRS, SDD, trazabilidad y evidencias. |

## Instalación y ejecución local (Windows PowerShell)

1. Instalar Python 3.12 y PostgreSQL. Crear una base de desarrollo y un usuario con permisos sobre ella; utilizar exclusivamente datos ficticios.
2. Clonar el repositorio (requiere acceso) y situarse en su raíz:
   ```powershell
   git clone https://github.com/harrypotes10/SGM.git
   cd SGM
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Crear el archivo local de configuración solamente si no existe:
   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```
   Configurar `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME` y `SECRET_KEY` con valores propios. Usar una clave aleatoria de al menos 32 caracteres (por ejemplo, generada localmente con `python -c "import secrets; print(secrets.token_hex(32))"`). No compartir ni versionar `.env`, claves o tokens. `FACTURACION_MODO` es opcional y su valor predeterminado es `simulada`.
4. Aplicar las migraciones y crear el primer administrador local si todavía no existe:
   ```powershell
   .\.venv\Scripts\python.exe -m flask --app run:app db upgrade
   .\.venv\Scripts\python.exe -m scripts.crear_admin
   ```
5. Iniciar la aplicación:
   ```powershell
   .\.venv\Scripts\python.exe run.py
   ```
   Abrir `http://127.0.0.1:5000/swagger`. La ruta local `GET /test-db` permite comprobar la conexión.
6. Iniciar sesión en `POST /api/auth/login`. En Swagger, seleccionar **Authorize** y escribir `Bearer ` seguido del token recibido. Crear los usuarios de prueba mediante la API como administrador.

Para una copia existente, no recrear el entorno ni sobrescribir `.env`: actualizar con `git pull --ff-only origin main` (estando en `main` y con el árbol limpio), instalar dependencias y comprobar las migraciones.

## Módulos y servicios principales

Todas las rutas de la tabla tienen prefijo `/api/`. Consultar Swagger para los parámetros, cuerpos y respuestas de cada operación.

| Módulo | Operaciones principales |
|---|---|
| Autenticación y usuarios | `POST auth/login`; `GET/POST usuarios/`; `PATCH usuarios/{usuario_id}/estado`. |
| Configuración | `GET/POST configuracion/`; cambio de stock mínimo por producto en inventario. |
| Proveedores | `GET/POST proveedores/`; consulta y mantenimiento de proveedor por ID. |
| Pedidos | `GET/POST pedidos/`; `GET pedidos/{pedido_id}`; `GET pedidos/proveedor/{proveedor_id}` con `fecha_inicio` y `fecha_fin`. |
| Inventario | `GET/POST inventario/productos`; consulta por ID, alertas, movimientos, ajustes, recepciones; `PATCH inventario/productos/{producto_id}/categoria` y `/stock-minimo`. |
| Etiquetas | `GET inventario/productos/{producto_id}/etiqueta.pdf` (PDF Code 128). |
| Ventas y comprobantes | `GET/POST ventas/`; consulta por ID; `GET ventas/{venta_id}/ticket`; `GET/POST ventas/{venta_id}/factura`. |
| Promociones | `GET/POST promociones/`; consulta por ID y cambio de estado. |
| Caja | Consulta de sesiones y movimientos; `POST caja/abrir`, `POST caja/movimientos` y `POST caja/cerrar`. |
| Clientes | `GET/POST clientes/`; consulta por ID; `GET clientes/{cliente_id}/historial` con `inicio` y `fin`. |
| Reportes | `GET reportes/inventario`, `reportes/ventas`, `reportes/caja/{sesion_id}` y `reportes/clientes-frecuentes`. |

En ventas, `importe_recibido` es obligatorio y debe coincidir exactamente con el total calculado por el servidor. Se admiten Efectivo, Tarjeta y Transferencia como métodos registrados (sin integración con procesadores de pago). Entre promociones vigentes para un mismo producto se aplica el mayor descuento. La factura es simulada: enviar `{"simulated_result":"rechazada"}` o `{"simulated_result":"autorizada"}` al servicio POST; un rechazo admite reintento y la autorización es idempotente. No se emiten documentos fiscales ni se establece comunicación con el SRI.

## Autenticación y permisos

- Las operaciones registradas de `/api/` requieren token salvo el inicio de sesión. Las rutas nuevas deben declararse en `app/authorization.py`.
- Administrador: supervisión de operaciones, gestión de usuarios, registro de productos, ajustes manuales, ingresos/egresos, reportes e historial de compras.
- Cajero: ventas, comprobantes, apertura/cierre, clientes, consultas de catálogo, caja y promociones.
- Bodeguero: proveedores, pedidos, consultas de inventario, stock mínimo, recepciones y etiquetas.
- En las operaciones de caja, ventas, ajustes y recepciones, el actor se obtiene del token; si se envía `usuario_id`, debe coincidir con el usuario autenticado.
- Sin token válido: 401; con permiso insuficiente: 403. La autorización es por operación y rol, no por propiedad individual de todos los recursos.

## Pruebas y estado de integración

Versión de código verificada: `2910d70` en `main` (14 de diciembre de 2026, antes de actualizar esta documentación).

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m flask --app run:app db current
.\.venv\Scripts\python.exe -m flask --app run:app db heads
```

| Verificación | Resultado observado el 14/12/2026 |
|---|---|
| Pruebas automatizadas | 27 ejecutadas, 27 aprobadas (`OK`), 12.848 segundos. |
| Base de datos de desarrollo | Conexión PostgreSQL confirmada por Alembic. |
| Migración actual y disponible | `b93f04a6c217 (head)` en ambos comandos. |
| Git antes de la actualización documental | `main` sincronizada con `origin/main`, árbol limpio. |

Las pruebas automatizadas usan SQLite temporal en memoria. No certifican concurrencia, migraciones o rendimiento de PostgreSQL. Las verificaciones manuales en Swagger están registradas en la documentación de pruebas; no se ha repetido cada escenario manual el 14/12. El resultado `OK` coexistió con advertencias de obsolescencia de `datetime.utcnow()` y `Query.get()`.

## Trabajo colaborativo

- Harry Potes: módulos iniciales de configuración, proveedores, inventario, ventas, promociones y caja; ampliaciones de productos, pedidos, recepciones, stock mínimo, promociones y pagos (Issues #7 y #8).
- Isaac Moreno: clientes, reportes, pruebas y validaciones de caja, documentación, autenticación y usuarios, autorización por roles, etiquetas PDF y comprobantes (Issues #2 a #6, además de aportes iniciales).
- La rama `feature/completar-sgm-isaac` se integró mediante el Pull Request #10, según el historial local. Los commits de ambos integrantes se encuentran en `main`. El Issue #9 corresponde a la verificación final de integración.

Consultar el historial real, Issues y pull requests para atribución y estado de seguimiento. Se utilizó ChatGPT como apoyo de desarrollo y documentación; la declaración individual y la revisión crítica se consignan en el informe T02.03 y en la trazabilidad.

## Documentación y evidencias

| Documento | Contenido |
|---|---|
| [SRS T02.01](docs/SRS-T02.01.pdf) | 24 requerimientos funcionales, 9 no funcionales y criterios de aceptación. |
| [SDD T02.02](docs/SDD-T02.02.pdf) | Arquitectura, diseño y modelos del sistema. |
| [Pruebas funcionales y trazabilidad](docs/pruebas-y-trazabilidad.md) | Matriz actualizada, resultados, historial y limitaciones. |
| [Evidencias de pedidos, recepciones y productos](docs/pruebas/evidencias_issue_7.md) | Pruebas manuales de RF-02, RF-05, RF-06 y RF-08. |
| [Evidencias de stock mínimo, promociones y pagos](docs/pruebas/evidencias_issue_8_rf03_rf12_rf16.md) | Pruebas automatizadas y manuales de RF-03, RF-12 y RF-16. |

## Alcance y limitaciones

El backend incorpora servicios para los módulos previstos; la aprobación de 27 pruebas no equivale a cumplimiento completo de todos los criterios de la SRS. Quedan por verificar la concurrencia de apertura de caja, ajustes y recepciones, la duplicación de recepciones mientras un pedido sigue pendiente, la reversión ante fallos de persistencia y la auditoría completa. Los reportes agrupan por nombre/categoría actuales; las ventas anteriores a la migración histórica muestran nombre/código actuales con marca explícita. El ticket es una respuesta JSON, no una impresión física. La factura simulada no conserva historial separado de intentos ni tiene validez fiscal. No se han acreditado HTTPS, disponibilidad, rendimiento, respaldo/restauración, usabilidad con cinco usuarios o compatibilidad completa de navegadores. Usar solo datos ficticios y entorno local; no publicar el servidor de desarrollo en Internet.
