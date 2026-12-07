import threading
import time

from django.db import close_old_connections, transaction
from django.utils import timezone

_started = False
_guard = threading.Lock()


def process_jobs():
    from firings.models import Job

    finished = 0
    pending_ids = list(
        Job.objects.filter(kind=Job.Kind.FIRING_NOTICE, status=Job.Status.PENDING)
        .order_by('created_at')
        .values_list('pk', flat=True)
    )
    for job_id in pending_ids:
        if _finish_job(job_id):
            finished += 1
    return finished


def _finish_job(job_id):
    from firings.models import Job

    try:
        with transaction.atomic():
            job = (
                Job.objects.select_for_update()
                .select_related('firing__kiln')
                .get(pk=job_id, status=Job.Status.PENDING)
            )
            _write_notices(job)
            job.status = Job.Status.DONE
            job.finished_at = timezone.now()
            job.last_error = ''
            job.save(update_fields=['status', 'finished_at', 'last_error'])
        return True
    except Job.DoesNotExist:
        return False
    except Exception as error:
        Job.objects.filter(pk=job_id, status=Job.Status.PENDING).update(
            status=Job.Status.FAILED,
            finished_at=timezone.now(),
            last_error=str(error),
        )
        return False


def _write_notices(job):
    from firings.models import Notification

    firing = job.firing
    when = timezone.localtime(firing.scheduled_for)
    message = (
        f'{firing.kiln.name} on {when:%d %b %Y %H:%M} is {firing.get_status_display().lower()}.'
    )
    recipient_ids = firing.bookings.values_list('booked_by_id', flat=True).distinct()
    for recipient_id in recipient_ids:
        Notification.objects.get_or_create(
            recipient_id=recipient_id,
            firing=firing,
            defaults={'message': message},
        )


def start_worker():
    global _started
    with _guard:
        if _started:
            return
        _started = True
    thread = threading.Thread(target=_loop, name='hearth-jobs', daemon=True)
    thread.start()


def _loop():
    while True:
        try:
            close_old_connections()
            process_jobs()
        except Exception:
            pass
        finally:
            close_old_connections()
        time.sleep(2)