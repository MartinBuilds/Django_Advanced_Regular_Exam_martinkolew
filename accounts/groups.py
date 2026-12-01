MEMBER = 'Member'
STEWARD = 'Steward'

MEMBER_PERMISSIONS = (
    ('pieces', 'view_piece'),
    ('pieces', 'add_piece'),
    ('pieces', 'change_piece'),
    ('pieces', 'delete_piece'),
    ('pieces', 'view_claybody'),
    ('pieces', 'view_glaze'),
    ('firings', 'view_firing'),
    ('firings', 'book_firing'),
    ('workshop', 'view_studio'),
    ('workshop', 'view_equipment'),
)

STEWARD_PERMISSIONS = (
    ('pieces', 'view_piece'),
    ('pieces', 'publish_piece'),
    ('pieces', 'view_claybody'),
    ('pieces', 'add_claybody'),
    ('pieces', 'change_claybody'),
    ('pieces', 'delete_claybody'),
    ('pieces', 'view_glaze'),
    ('pieces', 'add_glaze'),
    ('pieces', 'change_glaze'),
    ('pieces', 'delete_glaze'),
    ('workshop', 'view_studio'),
    ('workshop', 'add_studio'),
    ('workshop', 'change_studio'),
    ('workshop', 'delete_studio'),
    ('workshop', 'view_equipment'),
    ('workshop', 'add_equipment'),
    ('workshop', 'change_equipment'),
    ('workshop', 'delete_equipment'),
    ('firings', 'view_firing'),
    ('firings', 'add_firing'),
    ('firings', 'change_firing'),
    ('firings', 'delete_firing'),
    ('firings', 'book_firing'),
)

def ensure_groups(sender=None, **kwargs):
    from django.apps import apps
    from django.contrib.auth.management import create_permissions
    from django.contrib.auth.models import Group, Permission
    from django.db import DatabaseError, connection

    try:
        ready = 'auth_permission' in connection.introspection.table_names()
    except DatabaseError:
        return
    if not ready:
        return
    for label in ('accounts', 'workshop', 'pieces', 'firings'):
        create_permissions(apps.get_app_config(label), verbosity=0)
    member, _created = Group.objects.get_or_create(name=MEMBER)
    steward, _created = Group.objects.get_or_create(name=STEWARD)
    member.permissions.set(_permissions(Permission, MEMBER_PERMISSIONS))
    steward.permissions.set(_permissions(Permission, STEWARD_PERMISSIONS))

def _permissions(permission_model, pairs):
    found = []
    for app_label, codename in pairs:
        found.append(
            permission_model.objects.get(
                content_type__app_label=app_label,
                codename=codename,
            )
        )
    return found