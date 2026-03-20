"""Constants and mappings for AutoEco."""

# Mapping of official store names to human-readable names
STORE_NAMES = {
    'АКЦИОНЕРНОЕ ОБЩЕСТВО "ТОРГОВЫЙ ДОМ ПЕРЕКРЕСТОК"': "Перекрёсток",
    'АКЦИОНЕРНОЕ ОБЩЕСТВО "ТОРГОВЫЙ ДОМ "ПЕРЕКРЁСТОК"': "Перекрёсток",
    "АО ТД Перекресток": "Перекрёсток",
    'ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "ИНТЕРНЕТ РЕШЕНИЯ"': "Ozon",
    'ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "СИТИ РЕСТОРАНТС"': "Rostics",
    'ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "ПИЦЦА ВЕНЧУР"': "Додо пицца",
    'ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "ОБЛАКА"': "Додо пицца",
    'ПУБЛИЧНОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО "МОСКОВСКАЯ ГОРОДСКАЯ ТЕЛЕФОННАЯ СЕТЬ"': "МГТС",
    'ГУП "Московский метрополитен"': "Мосметро",
    'ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ "СИСТЕМА ПБО"': "Вкусно и точка",
    'АО "Центральная ППК"': "ЦППК",
    'ООО "Агроторг"': "Пятерочка",
    # Add more store mappings here as needed
}

# Mapping of VAT codes to actual percentages
# Based on FNS (ФНС) documentation and receipt analysis
# Коды НДС согласно приказу ФНС России от 21.03.2017 N ММВ-7-20/229@
VAT_RATES = {
    1: 20,  # НДС 20% (основная ставка с 01.01.2019)
    2: 10,  # НДС 10% (льготная ставка)
    3: 20,  # НДС 20/120 (расчётная ставка 20%)
    4: 10,  # НДС 10/110 (расчётная ставка 10%)
    5: 0,  # НДС 0% (экспорт, международные перевозки)
    6: 0,  # Без НДС (товар не облагается НДС)
    7: 0,  # НДС не облагается (УСН, ЕНВД, ПСН)
    9: 5,  # НДС 5/105 (расчётная ставка ~5%)
    10: 20,  # НДС 20/120 (альтернативный код)
    11: 22,  # НДС 10/110 (альтернативный код)
    12: 20,  # НДС 22/122 (расчётная ставка ~20%, старая 18%)
}


def get_store_name(official_name: str) -> str:
    """
    Get human-readable store name from official name.

    Args:
        official_name: Official store name from receipt

    Returns:
        Human-readable store name or original name if not found in mapping
    """
    if not official_name:
        return ""

    # Clean up the name (remove extra spaces)
    cleaned_name = " ".join(official_name.split())

    # Return mapped name or original if not found
    return STORE_NAMES.get(cleaned_name, cleaned_name)


def get_vat_rate(vat_code: int) -> int | None:
    """
    Get VAT percentage from VAT code.

    Args:
        vat_code: VAT code from receipt (1-7, 9, 12, etc.)

    Returns:
        VAT percentage (int) or None if VAT is not applicable
    """
    return VAT_RATES.get(vat_code, vat_code)
