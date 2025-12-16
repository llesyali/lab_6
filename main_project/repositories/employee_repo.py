from django.db.models import Count
from ..models import Employee

def employee_repo():
    return Employee.objects.annotate(vehicle_count=Count('vehicle_employee__vehicle')
                                     ).filter(vehicle_count__gt=1
                                              ).values('surname', 'name', 'vehicle_count')


"""
SELECT 
    e.Employee_id,
    e.Surname,
    e.Name,
    COUNT(ve.Vehicle_id) AS vehicles_count
FROM Employee e
JOIN Vehicle_employee ve ON ve.Employee_id = e.Employee_id
GROUP BY e.Employee_id, e.Surname, e.Name
HAVING vehicles_count > 1;

"""