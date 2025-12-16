from django.db.models import Count, F, ExpressionWrapper, IntegerField

from ..models import Race


def race_repo():
    return (Race.objects.annotate(sold=Count('ticket')
                                  ).annotate(available=ExpressionWrapper(F('vehicle__place_amount') - F('sold'),output_field=IntegerField())
                                             ).filter(available__gt=0).values('race_id', 'available'))


"""
SELECT 
    r.race_id,
    v.place_amount,
    COUNT(t.ticket_id) AS avialable
FROM race r
JOIN vehicle v ON v.vehicle_id = r.vehicle_id
JOIN ticket t ON t.race_id = r.race_id
GROUP BY r.race_id, v.place_amount
HAVING COUNT(t.ticket_id) < v.place_amount;
"""