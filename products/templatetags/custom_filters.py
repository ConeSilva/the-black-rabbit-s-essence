from django import template
from decimal import Decimal, InvalidOperation

register = template.Library()

@register.filter(name='precio_ar')
def precio_ar(value):
    """
    Convierte distintos formatos a formato AR:
    85000        -> $85.000,00
    85000.0      -> $85.000,00
    "85000,00"   -> $85.000,00
    "85.000,00"  -> $85.000,00
    """
    if value is None:
        return ""

    # Lo convierto a string para poder normalizar separadores
    s = str(value).strip()

    # Normalizar: dejar todo en formato "12345.67"
    if "," in s and "." in s and s.rfind(",") > s.rfind("."):
        # Caso "85.000,00" -> "85000.00"
        s = s.replace(".", "").replace(",", ".")
    elif "," in s and "." not in s:
        # Caso "85000,00" -> "85000.00"
        s = s.replace(",", ".")

    try:
        n = Decimal(s)
    except (InvalidOperation, ValueError, TypeError):
        # Si no se puede convertir, devuelvo lo que vino
        return value

    # 85000 -> '85,000.00'
    s = f"{n:,.2f}"

    # Pasar a formato AR: 85,000.00 -> 85.000,00
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")

    return f"${s}"
