from django import template
from .permissions import PERMISSION_FA, _translate_action, _translate_model, perm_fa

register = template.Library()

# Register the same filter under this library name
register.filter('perm_fa', perm_fa)

