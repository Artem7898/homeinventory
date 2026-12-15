"""Expose admin messages missing from Unfold and Axes to Django makemessages.

The dependencies already call gettext at runtime. Keep these IDs in sync with
the installed templates and widgets when upgrading admin dependencies.
"""

from django.utils.translation import gettext_noop, ngettext_lazy

# Navigation and sign-in
gettext_noop('Welcome back to')
gettext_noop('Welcome')
gettext_noop('Return to site')
gettext_noop('Go back')
gettext_noop('All applications')
gettext_noop('Models in the %(name)s application')
gettext_noop('Search apps and models...')
gettext_noop('Light')
gettext_noop('Dark')
gettext_noop('System')
gettext_noop('Toggle password visibility')
gettext_noop('Forgotten your password or username?')
gettext_noop('You have been successfully logged out from the administration')
gettext_noop("After you've created a user, you’ll be able to edit more user options.")
gettext_noop('Raw passwords are not stored, so there is no way to see this user’s password, but you can change the password using <a href="{}" class="text-primary-600 dark:text-primary-500">this form</a>.')

# Keyboard shortcuts and command menu
gettext_noop('Available shortcuts')
gettext_noop('Changelist shortcuts')
gettext_noop('Command tool shortcuts')
gettext_noop('Global shortcuts')
gettext_noop('Create new record')
gettext_noop('Navigate')
gettext_noop('Open command tool')
gettext_noop('Open selection')
gettext_noop('Open selection in new tab')
gettext_noop('Open shortcuts list')
gettext_noop('Select')
gettext_noop('Toggle dark/light mode')
gettext_noop('Toggle filter')
gettext_noop('Toggle sidebar')
gettext_noop('Type to search')
gettext_noop('Recent searches')
gettext_noop('Nothing matched your search')

# Lists, actions and forms
gettext_noop('Apply Filters')
gettext_noop('Filters')
gettext_noop('Reset filters')
gettext_noop('No results found')
gettext_noop('This page yielded into no results.')
gettext_noop('No data')
gettext_noop('Click here to select the objects across all pages')
gettext_noop('Run the selected action')
gettext_noop('Select action')
gettext_noop('Select action to run')
gettext_noop('Select record')
gettext_noop('Select value')
gettext_noop('General')
gettext_noop('Add row')
gettext_noop('Submit')
gettext_noop('Previous')
gettext_noop('Date')
gettext_noop('True')
gettext_noop('False')
gettext_noop('Click to cancel')
gettext_noop('Click to download')
gettext_noop('Choose file to upload')
gettext_noop('Image preview')
gettext_noop('Record picture')
gettext_noop('This item will be deleted.')
gettext_noop('Are you sure you want to delete the %(object_name)s "%(escaped_object)s"? All of the following related items will be deleted:')
gettext_noop("Deleting the %(object_name)s '%(escaped_object)s' would require deleting the following protected related objects:")
gettext_noop("Deleting the %(object_name)s '%(escaped_object)s' would result in deleting related objects, but your account doesn't have permission to delete the following types of objects:")

# Axes admin
gettext_noop('Attempt Remaining')
gettext_noop('Clean up expired attempts')
gettext_noop('Locked Out')
gettext_noop('Not set')
gettext_noop('Access Attempt')
gettext_noop('Expires At')
gettext_noop('HTTP Accept')
gettext_noop('Session key hash (sha256)')
gettext_noop('The time when access attempt expires and is no longer valid.')
gettext_noop('User Agent')
gettext_noop('access attempt expiration')
gettext_noop('access attempt expirations')

# Preserve the whitespace in the command menu’s blocktranslate tag.
ngettext_lazy(
    '\n            Found <span class="font-medium text-important">%(counter)s</span> result in %(time)s seconds\n        ',
    '\n            Found <span class="font-medium text-important">%(counter)s</span> results in %(time)s seconds\n        ',
    "counter",
)
