from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from .models import Membership, Workspace


class WorkspaceForm(forms.ModelForm):
    class Meta:
        model = Workspace
        fields = ['name', 'kind']


class MembershipForm(forms.Form):
    username = forms.CharField(label=_('Existing username'), max_length=150)
    role = forms.ChoiceField(label=_('Role'), choices=Membership.Role.choices, initial=Membership.Role.VIEWER)

    def clean_username(self):
        value = self.cleaned_data['username']
        try:
            self.user = get_user_model().objects.get(username=value, is_active=True)
        except get_user_model().DoesNotExist:
            raise forms.ValidationError(_('No active user has that username.')) from None
        return value
