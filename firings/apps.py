import os
import sys
from pathlib import Path
from django.apps import AppConfig


class FiringsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'firings'
    verbose_name = 'Firings'

    def ready(self):
        if not _run_worker():
            return
        from firings.jobs import start_worker

        start_worker()

def _run_worker():
    if os.environ.get('RUN_MAIN') == 'true':
        return True
    return Path(sys.argv[0]).name != 'manage.py'