from django.db import models
from django.utils.translation import gettext_lazy as _
from workspaces.models import WorkspaceBoundModel


class Category(WorkspaceBoundModel):
    name = models.CharField(_('Name'), max_length=100)
    icon = models.CharField(_('Icon'), max_length=50, blank=True)

    class Meta:
        ordering = ['name', 'pk']
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')

    def __str__(self):
        return self.name
