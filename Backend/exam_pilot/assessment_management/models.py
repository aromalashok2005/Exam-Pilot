from datetime import date, datetime, timedelta
from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.utils import timezone
from django.utils.text import slugify

from accounts.models import User


class Assessment(models.Model):    

    title = models.CharField(max_length=200)

    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True
    )

    batch= models.CharField(max_length=100)

    
    tutor = models.ForeignKey(
       User,
        on_delete=models.CASCADE,
        related_name="created_assesment"
    )
 
    duration = models.IntegerField()
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        if self.start_time and self.duration:
            self.end_time = (
                datetime.combine(
                    self.date or date.today(), self.start_time
                ) + timedelta(minutes=self.duration)
            ).time()

        super().save(*args, **kwargs)

    def check_submission_window(self, now=None):
        current_dt = timezone.localtime(now)
        start_dt = timezone.make_aware(
            datetime.combine(self.date, self.start_time)
        )
        end_dt = timezone.make_aware(
            datetime.combine(self.date, self.end_time)
        )
        if self.end_time < self.start_time:
            end_dt += timedelta(days=1)

        if current_dt < start_dt:
            return "submissions have not started"
        if current_dt > end_dt:
            return "submissions have ended"
        return None

    @property
    def total_marks(self):
        total = self.questions.aggregate(total=Sum("max_marks"))["total"]
        return total if total is not None else Decimal("0.00")

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]