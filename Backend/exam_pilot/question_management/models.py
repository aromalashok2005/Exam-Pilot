from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils.text import slugify

from assessment_management.models import Assessment

class Question(models.Model):
    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="questions"
    )
    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(null=True)
    max_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    sample_input = models.TextField(max_length=300,null=True,blank=True)
    sample_output = models.TextField(max_length=300,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def save(self,*args,**kwargs):
            if self._state.adding:
                highest_order = (
                    Question.objects.filter(assessment=self.assessment)
                    .aggregate(highest=models.Max("order"))["highest"]
                    or 0
                )
                self.order = highest_order + 1

            if not self.slug:
                base_slug = slugify(self.title)
                self.slug = base_slug
                suffix = 2
                while Question.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                    self.slug = f"{base_slug}-{suffix}"
                    suffix += 1

            super().save(*args,**kwargs)
    

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["order"]
        unique_together = ["assessment","order"]

