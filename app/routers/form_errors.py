from pydantic import ValidationError


def field_errors(error: ValidationError) -> dict[str, str]:
    """Translate schema failures into messages next to the submitted fields."""
    messages = {}
    for item in error.errors(include_input=False, include_url=False):
        field = str(item['loc'][0])
        if field in messages:
            continue
        kind = item['type']
        bounds = item.get('ctx', {})
        if field == 'email':
            message = 'Введите корректный адрес электронной почты.'
        elif kind == 'string_too_long':
            message = f"Не более {bounds['max_length']} символов."
        elif kind == 'string_too_short' and bounds.get('min_length', 1) > 1:
            message = f"Не менее {bounds['min_length']} символов."
        elif kind == 'greater_than_equal':
            message = f"Укажите число не меньше {bounds['ge']}."
        elif kind == 'less_than_equal':
            message = f"Укажите число не больше {bounds['le']}."
        elif kind.startswith('int_'):
            message = 'Введите целое число.'
        elif kind == 'value_error':
            message = str(bounds['error'])
        else:
            message = 'Заполните это поле.'
        messages[field] = message
    return messages
