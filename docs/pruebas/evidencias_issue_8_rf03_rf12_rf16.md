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
