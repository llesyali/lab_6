from django.db.models import Sum
from ..models import Race

def ticket_race():
   return (Race.objects.annotate(income=Sum('ticket__price')).order_by('-income').
           values('race_id', 'income'))


"""SELECT 
    r.Race_id,
    SUM(t.Price) AS total_income
FROM Race r
JOIN Ticket t ON t.Race_id = r.Race_id
GROUP BY r.Race_id
ORDER BY total_income DESC
LIMIT 3;
"""