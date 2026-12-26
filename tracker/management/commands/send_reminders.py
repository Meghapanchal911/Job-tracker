from django.core.management.base import BaseCommand
from django.utils import timezone

from tracker.models import Reminder


class Command(BaseCommand):
    help = "List reminders that are due and not yet done"

    def handle(self, *args, **options):
        today = timezone.localdate()
       
        reminders = (
            Reminder.objects
            .filter(due_date__lte=today, done=False)
            .select_related("application__company", "application__user")
        )

        if not reminders:
            self.stdout.write("No reminders due.")
            return

        for r in reminders:
            self.stdout.write(
                f"[{r.application.user.username}] {r.due_date}: "
                f"{r.application.role} at {r.application.company.name} - {r.note}"
            )