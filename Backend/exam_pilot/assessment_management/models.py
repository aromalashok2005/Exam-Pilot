from django.db import models

# Create your models here.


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

    
    trainer = models.ForeignKey(
       User,
        on_delete=models.CASCADE,
        related_name="created_courses"
    )
 
    duration = models.PositiveIntegerField(
        help_text="Assessment duration in hours"
    )

    start_time = models.DateTimeField(null=True)

    end_time = models.DateTimeField(null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title) 

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]