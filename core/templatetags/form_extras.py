from django import template

register = template.Library()

@register.filter(name="add_class")
def add_class(field, css):
    """
    Uso: {{ form.campo|add_class:"classes..." }}
    Se for um BoundField, injeta classes no widget.
    Se não for (ex.: string vazia porque o campo não existe), retorna como está.
    """
    # Se não for um campo de formulário (BoundField), evita quebrar o template
    if not hasattr(field, "as_widget"):
        return field

    attrs = getattr(field.field.widget, "attrs", {}).copy()
    existing = attrs.get("class", "")
    attrs["class"] = (existing + " " + css).strip()
    return field.as_widget(attrs=attrs)
