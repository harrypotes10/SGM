# Evidencias automatizadas – Issue #8 (RF-03, RF-12 y RF-16)

**Proyecto:** Sistema de Gestión de Minimercado (SGM)  
**Fecha de ejecución:** 13 de diciembre de 2026  
**Entorno:** SQLite en memoria mediante las pruebas automatizadas del proyecto.

## Comando ejecutado

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Resultados observados

- Resultado final: **27 pruebas ejecutadas, todas aprobadas** (`Ran 27 tests`, `OK`).
- RF-03: `test_actualizar_stock_minimo_y_alertas_con_permisos` aprobó el cambio de mínimo de 5 a 10, la aparición del producto en alertas, el rechazo a Cajero, el mínimo negativo y el producto inexistente.
- RF-12: `test_promociones_aceptan_limites_y_aplican_solo_mayor` aprobó los límites de 0 % y 100 %, rechazó valores fuera de rango y fechas de vigencia iguales o invertidas, y comprobó que entre promociones activas de 10 % y 15 % se aplicó 15 % (total de USD 8,50 sobre USD 10,00).
- RF-16: `test_pago_debe_coincidir_exactamente_y_rechazo_no_deja_cambios` rechazó USD 11 para una venta de USD 12 sin cambios en ventas, tickets, pagos, movimientos ni stock; aceptó USD 12 y registró ese importe.

Estos resultados corresponden a pruebas automatizadas locales; no representan una ejecución manual contra un despliegue externo.

## Evidencias manuales mediante Swagger

Las siguientes evidencias corresponden a las pruebas manuales indicadas, realizadas mediante Swagger contra PostgreSQL.

### RF-03 – Stock mínimo y configuración comercial

En la consulta inicial de configuración se observaron moneda **USD**, nombre comercial **“Minimercado SGM”** y datos comerciales **“Sistema de Gestion de Minimercado”**.

El producto ID 1 tenía un stock mínimo inicial de 5. Se actualizó mediante:

```http
PATCH /api/inventario/productos/1/stock-minimo
```

Se configuró el nuevo mínimo en 10. La respuesta fue **HTTP 200** y confirmó `stock_minimo = 10`. En la consulta posterior, la moneda, el nombre comercial y los datos comerciales permanecieron sin cambios.

### RF-12 – Promociones

Se crearon dos promociones vigentes para el producto ID 1, una del 10 % y otra del 15 %, ambas con vigencia del 1 al 31 de diciembre de 2026. Se abrió la sesión de caja ID 1 con saldo inicial de USD 20 y se registró una venta del producto ID 1, cantidad 1.

La venta ID 1 respondió **HTTP 201** y quedó **Confirmada**, con subtotal de **USD 2,00**, descuento de **USD 0,30** y total de **USD 1,70**. El descuento aplicado corresponde a la promoción mayor, del 15 %.

### RF-16 – Validación de pagos

Se utilizó el producto Aceite, ID 3, con precio de **USD 2,50** y stock inicial observado de **10 unidades**.

Se intentó pagar **USD 2,49** para una venta de USD 2,50. El resultado fue **HTTP 400** con el mensaje:

```text
El importe recibido debe coincidir exactamente con el total de la venta
```

Después del rechazo, el stock permaneció en 10 unidades.

Luego se confirmaron tres ventas, cada una por una unidad y USD 2,50:

- Pago exacto en efectivo: venta ID 2, confirmada, **HTTP 201**.
- Pago con tarjeta: venta ID 3, confirmada por USD 2,50. El código HTTP no fue proporcionado en la evidencia disponible.
- Pago por transferencia: venta ID 4, confirmada por USD 2,50. El código HTTP no fue proporcionado en la evidencia disponible.

El stock final observado fue de **7 unidades**, consistente con el descuento de una unidad por cada una de las tres ventas aceptadas.

### Resumen de resultados

| Requisito | Pruebas automatizadas | Pruebas manuales mediante Swagger |
|---|---|---|
| RF-03 | Aprobadas: cambio del mínimo de 5 a 10, alerta actualizada, permisos, valor negativo y producto inexistente. | Aprobadas según los resultados registrados: HTTP 200, mínimo actualizado a 10 y configuración comercial sin cambios. |
| RF-12 | Aprobadas: límites de 0 % y 100 %, validación de fechas y aplicación de la promoción mayor entre 10 % y 15 %. | Aprobada según los resultados registrados: venta confirmada con 15 % de descuento y total de USD 1,70. |
| RF-16 | Aprobadas: rechazo de pago incorrecto sin cambios persistidos y aceptación del importe exacto. | Aprobadas según los resultados registrados: USD 2,49 rechazados con HTTP 400 sin afectar el stock; efectivo por USD 2,50 con HTTP 201; ventas con tarjeta y transferencia confirmadas, sin código HTTP documentado. |

Las evidencias manuales anteriores cubren únicamente los escenarios descritos. No se atribuyen códigos HTTP a las operaciones con tarjeta ni transferencia porque no constan en la evidencia disponible.
