from ..models import Company
from django.db.models import Avg, Min, Max

def company_repo():
    return (Company.objects.annotate(avg_price=Avg('vehicle__race__ticket__price')).
            filter(avg_price__gt=300))

"""
SELECT 
    c.company_id,
    c.name_company,
    AVG(t.price) AS avg_price
FROM company c
JOIN vehicle v ON v.company_id = c.company_id
JOIN race r ON r.vehicle_id = v.vehicle_id
JOIN ticket t ON t.race_id = r.race_id
GROUP BY c.company_id, c.name_company
HAVING AVG(t.price) > 300;

"""


def company_repo_place():
    return Company.objects.annotate(avg_places=Avg('vehicle__place_amount'),
                                    min_places=Min('vehicle__place_amount'),
                                    max_places=Max('vehicle__place_amount')
                                    ).values('company_id','name_company',
                                             'avg_places', 'min_places', 'max_places')


"""
SELECT 
    c.Company_id,
    c.Name_company,
    AVG(v.Place_amount) AS avg_places,
    MIN(v.Place_amount) AS min_places,
    MAX(v.Place_amount) AS max_places
FROM Company c
JOIN Vehicle v ON v.Company_id = c.Company_id
GROUP BY c.Company_id, c.Name_company;
"""