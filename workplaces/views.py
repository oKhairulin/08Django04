from django.http import HttpResponse
from .models import Workplace


def workplace_list(request):
    try:
        workplaces = Workplace.objects.all()
        if not workplaces.exists():
            return HttpResponse("<h1>Рабочие места</h1><p>Нет рабочих мест в базе данных. Добавьте их через <a href='/admin/'>административную панель</a>.</p>")
        
        output = "<h1>Рабочие места:</h1><ul>"
        for workplace in workplaces:
            output += f"<li>{workplace.name} - {workplace.location}</li>"
        output += "</ul>"
        output += "<p><a href='/admin/'>Добавить новые рабочие места</a></p>"
        return HttpResponse(output)
    except Exception as e:
        return HttpResponse(f"<h1>Ошибка</h1><p>{str(e)}</p>")
    