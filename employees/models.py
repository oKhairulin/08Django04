from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from ckeditor.fields import RichTextField
import os


# Модели
class SkillCategory(models.Model):
    SKILL_CATEGORIES = [
        ('frontend', 'Фронтенд'),
        ('backend', 'Бэкенд'),
        ('testing', 'Тестирование'),
        ('management', 'Управление проектами'),
        ('other', 'Прочее'),
    ]
    
    name = models.CharField(
        max_length=20,
        choices=SKILL_CATEGORIES,
        unique=True,
        verbose_name='Категория навыка'
    )
    description = models.TextField(verbose_name='Описание навыка', blank=True)
    
    class Meta:
        verbose_name = 'Категория навыка'
        verbose_name_plural = 'Категории навыков'
    
    def __str__(self):
        return self.get_name_display()


class Skill(models.Model):
    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        verbose_name='Категория'
    )
    name = models.CharField(max_length=100, verbose_name='Название навыка')
    description = models.TextField(verbose_name='Описание', blank=True)
    
    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'
    
    def __str__(self):
        return f"{self.name} ({self.category.get_name_display()})"


class EmployeeSkill(models.Model):
    employee = models.ForeignKey(
        'Employee',
        on_delete=models.CASCADE,
        verbose_name='Сотрудник'
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        verbose_name='Навык'
    )
    level = models.IntegerField(
        verbose_name='Уровень освоения',
        choices=[(i, str(i)) for i in range(1, 11)]
    )
    
    class Meta:
        verbose_name = 'Навык сотрудника'
        verbose_name_plural = 'Навыки сотрудников'
        unique_together = ('employee', 'skill')
    
    def __str__(self):
        return f"{self.employee} - {self.skill} (Уровень: {self.level})"


def employee_image_upload_path(instance, filename):
    return f'employees/{instance.employee.id}/images/{filename}'


class EmployeeImage(models.Model):
    employee = models.ForeignKey(
        'Employee',
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Сотрудник'
    )
    image = models.ImageField(
        upload_to=employee_image_upload_path,
        verbose_name='Изображение'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Порядковый номер'
    )
    
    class Meta:
        verbose_name = 'Изображение сотрудника'
        verbose_name_plural = 'Изображения сотрудников'
        ordering = ['order']
    
    def __str__(self):
        return f"Изображение {self.order} для {self.employee}"
    
    def delete(self, *args, **kwargs):
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)


class Employee(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),
    ]
    
    # Основные поля
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        verbose_name='Пол',
        blank=True
    )
    first_name = models.CharField(max_length=150, verbose_name='Имя')
    last_name = models.CharField(max_length=150, verbose_name='Фамилия')
    patronymic = models.CharField(
        max_length=150,
        verbose_name='Отчество',
        blank=True
    )
    
    # Связи
    workplace = models.OneToOneField(
        'workplaces.Workplace',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employee',
        verbose_name='Рабочее место'
    )
    skills = models.ManyToManyField(
        Skill,
        through=EmployeeSkill,
        through_fields=('employee', 'skill'),
        verbose_name='Навыки',
        blank=True
    )
    
    # Дополнительные поля
    hire_date = models.DateField(
        verbose_name='Дата трудоустройства',
        default=timezone.now
    )
    description = RichTextField(
        verbose_name='Описание',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
    
    def __str__(self):
        if self.patronymic:
            return f"{self.last_name} {self.first_name} {self.patronymic}"
        return f"{self.last_name} {self.first_name}"
    
    def get_full_name(self):
        if self.patronymic:
            return f"{self.last_name} {self.first_name} {self.patronymic}"
        return f"{self.last_name} {self.first_name}"
    
    def get_experience_days(self):
        return (timezone.now().date() - self.hire_date).days
    
    def get_main_image(self):
        return self.images.first()
    
    def clean(self):
        if self.workplace:
            # Импорт для избежать циклического импорта
            from workplaces.models import Workplace
            
            current_desk = self.workplace.desk_number
            
            # Навыки текущего сотрудника
            current_skills_categories = set(
                self.employeeskill_set.select_related('skill__category').values_list(
                    'skill__category__name', flat=True
                )
            )
            
            # Проверяем соседние столы
            adjacent_desks = [current_desk - 1, current_desk + 1]
            adjacent_workplaces = Workplace.objects.filter(
                desk_number__in=adjacent_desks
            ).exclude(employee__isnull=True)
            
            for workplace in adjacent_workplaces.select_related('employee'):
                adjacent_employee = workplace.employee
                if adjacent_employee:
                    adjacent_skills_categories = set(
                        adjacent_employee.employeeskill_set.select_related(
                            'skill__category'
                        ).values_list('skill__category__name', flat=True)
                    )
                    
                    # Проверка - тестировщик не может сидеть рядом с разработчиком
                    has_testing = 'testing' in current_skills_categories
                    has_development = any(cat in current_skills_categories 
                                        for cat in ['frontend', 'backend'])
                    
                    adjacent_has_testing = 'testing' in adjacent_skills_categories
                    adjacent_has_development = any(cat in adjacent_skills_categories 
                                                 for cat in ['frontend', 'backend'])
                    
                    if (has_testing and adjacent_has_development) or \
                       (has_development and adjacent_has_testing):
                        raise ValidationError(
                            f"Сотрудник с навыками тестирования не может работать "
                            f"рядом с разработчиком (стол {workplace.desk_number})"
                        )
                    