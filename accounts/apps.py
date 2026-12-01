from django.apps import AppConfig

class AccountsConfig(AppConfig):
    name = 'accounts'
    verbose_name = 'Accounts'

    def ready(self):
        from django.db.models.signals import post_migrate

        from accounts.groups import ensure_groups

        post_migrate.connect(ensure_groups, dispatch_uid='hearth_ensure_groups')