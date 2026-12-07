from django.core.management.base import BaseCommand

from firings.jobs import process_jobs


class Command(BaseCommand):
    help = 'Write notices for finished firings waiting in the queue.'

    def handle(self, *args, **options):
        finished = process_jobs()
        self.stdout.write(f'Finished {finished} job(s).')