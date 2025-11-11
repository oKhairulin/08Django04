from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Prefetch
from .models import Employee, EmployeeImage
from django.contrib.auth.decorators import login_required


@login_required
def home(request):
    # Оптимизированный запрос Главной страницы
    employees = Employee.objects.select_related('workplace').prefetch_related(
        Prefetch(
            'images',
            queryset=EmployeeImage.objects.order_by('order'),
            to_attr='ordered_images'
        ),
        'employeeskill_set__skill__category'
    ).order_by('-hire_date')[:4]
    
    total_employees = Employee.objects.count()
    
    context = {
        'employees': employees,
        'total_employees': total_employees,
    }
    return render(request, 'employees/home.html', context)


@login_required
def employee_list(request):
    # Оптимизированный запрос select_related и prefetch_related
    employee_list = Employee.objects.select_related('workplace').prefetch_related(
        Prefetch(
            'images',
            queryset=EmployeeImage.objects.order_by('order'),
            to_attr='ordered_images'
        ),
        'employeeskill_set__skill__category'
    ).order_by('-hire_date')
    
    # Пагинация
    paginator = Paginator(employee_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'employees/employee_list.html', context)

@login_required
def employee_detail(request, pk):
    # Оптимизированный запрос Карточка сотрудника
    employee = get_object_or_404(
        Employee.objects.select_related('workplace').prefetch_related(
            Prefetch(
                'images',
                queryset=EmployeeImage.objects.order_by('order'),
                to_attr='ordered_images'
            ),
            'employeeskill_set__skill__category'
        ),
        pk=pk
    )
    
    # Галерея без первого изображения
    gallery_images = employee.ordered_images[1:] if employee.ordered_images and len(employee.ordered_images) > 1 else []
    
    context = {
        'employee': employee,
        'gallery_images': gallery_images,
    }
    return render(request, 'employees/employee_detail.html', context)
