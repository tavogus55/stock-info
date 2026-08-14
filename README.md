# Stock Moves

Una pequena aplicacion de consola que usa `yfinance` (sin API key) para mostrar
cuanto cambia una accion en cada vela de 30 minutos posterior a una fecha y hora.
El porcentaje de cada linea se calcula comparando el cierre de esa vela de 30
minutos contra el cierre de la vela anterior, igual que el segundo numero entre
parentesis que muestran muchos graficos bursatiles.

## Requisitos e instalacion

Se requiere Python 3.8 o posterior. En PowerShell (puedes cambiar `3.8` por tu version):

```powershell
py -3.8 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Uso

Modo interactivo:

```powershell
python -m stock_moves
```

O pasando los datos directamente:

```powershell
python -m stock_moves --symbol AAPL --time "2026-08-11 10:00"
```

La hora se interpreta en la zona horaria del mercado del simbolo. Por ejemplo,
para `AAPL`, `10:00` significa 10:00 en Nueva York. El resultado tiene este formato:

```text
Agosto 11 (10:00-12:00, America/New_York) - AAPL
Cierre de la vela inicial: 100.00

30 minutos despues: -0.14%
60 minutos despues: +0.10%
90 minutos despues: -0.30%
120 minutos despues: -0.25%
```

Yahoo Finance limita las consultas intradia a los ultimos 60 dias. La fecha debe
ser un dia de mercado y el intervalo completo debe caer dentro del horario regular.
`yfinance` usa endpoints publicos de Yahoo y esta pensado para investigacion y uso
personal; no es una API oficial con garantia de servicio.

## Pruebas

```powershell
python -m pip install pytest
pytest
```
