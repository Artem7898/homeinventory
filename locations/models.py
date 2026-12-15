from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from workspaces.models import WorkspaceBoundModel


class Location(WorkspaceBoundModel):
    MAX_DEPTH = 30

    name = models.CharField(_('Name'), max_length=100)
    description = models.TextField(_('Description'), blank=True)
    parent = models.ForeignKey('self', on_delete=models.PROTECT, null=True, blank=True, related_name='children', verbose_name=_('Parent location'))

    class Meta:
        ordering = ['name', 'pk']
        verbose_name = _('Location')
        verbose_name_plural = _('Locations')

    def clean(self):
        super().clean()
        # The new location counts towards the limit even before its first save.
        seen = {self.pk}
        node = self.parent if self.parent_id else None
        while node is not None:
            if node.pk in seen:
                raise ValidationError({'parent': _('Locations cannot form a cycle.')})
            seen.add(node.pk)
            if len(seen) > self.MAX_DEPTH:
                raise ValidationError({'parent': _('The location hierarchy is too deep.')})
            node = node.parent

    @property
    def path(self):
        names = [self.name]
        node = self.parent
        seen = {self.pk}
        while node and node.pk not in seen:
            names.append(node.name)
            seen.add(node.pk)
            node = node.parent
        return ' → '.join(reversed(names))

    def __str__(self):
        return self.name
