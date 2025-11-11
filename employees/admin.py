from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Employee, Skill, SkillCategory, EmployeeSkill, EmployeeImage


# Административный интерфейс
class EmployeeImageInline(admin.TabularInline):
    model = EmployeeImage
    extra = 1
    fields = ['image', 'order']


class EmployeeSkillInline(admin.TabularInline):
    model = EmployeeSkill
    extra = 1


@admin.register(Employee)
class EmployeeAdmin(UserAdmin):
    list_display = ['username', 'last_name', 'first_name', 'patronymic', 'workplace', 'hire_date']
    list_filter = ['gender', 'hire_date', 'workplace']
    search_fields = ['username', 'first_name', 'last_name', 'patronymic']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': (
                'gender', 'patronymic', 'workplace', 'hire_date', 'description'
            )
        }),
    )
    
    inlines = [EmployeeImageInline, EmployeeSkillInline]


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ['get_name_display', 'description']
    list_filter = ['name']


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'description']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(EmployeeSkill)
class EmployeeSkillAdmin(admin.ModelAdmin):
    list_display = ['employee', 'skill', 'level']
    list_filter = ['skill__category', 'level']
    search_fields = ['employee__username', 'employee__last_name', 'skill__name']


@admin.register(EmployeeImage)
class EmployeeImageAdmin(admin.ModelAdmin):
    list_display = ['employee', 'order', 'image']
    list_filter = ['employee']
    search_fields = ['employee__username', 'employee__last_name']
    