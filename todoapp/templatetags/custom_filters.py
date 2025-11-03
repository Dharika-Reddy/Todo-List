from django import template

register = template.Library()

@register.filter
def split_by(value, separator):
    return value.split(separator)
