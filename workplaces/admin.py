from django.contrib import admin
from .models import Workplace


@admin.register(Workplace)
class WorkplaceAdmin(admin.ModelAdmin):
    list_display = ['desk_number', 'additional_info', 'get_employee']
    list_filter = ['desk_number']
    search_fields = ['desk_number', 'additional_info']
    
    def get_employee(self, obj):
        if hasattr(obj, 'employee'):
            return obj.employee.get_full_name()
        return "Не занято"
    get_employee.short_description = 'Сотрудник'
    