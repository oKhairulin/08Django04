from django.db import models
from django.core.exceptions import ValidationError


# Модели
class Workplace(models.Model):
    desk_number = models.IntegerField(
        unique=True,
        verbose_name='Номер стола'
    )
    additional_info = models.TextField(
        verbose_name='Дополнительная информация',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Рабочее место'
        verbose_name_plural = 'Рабочие места'
        ordering = ['desk_number']
    
    def __str__(self):
        return f"Стол №{self.desk_number}"
    
    def clean(self):
        # Проверка уникальности Номера стола
        if Workplace.objects.filter(desk_number=self.desk_number).exclude(pk=self.pk).exists():
            raise ValidationError(f'Стол с номером {self.desk_number} уже существует')
        