from ..models import Route
from django.db.models import Count
from django_mysql.models import GroupConcat


def get_route_stop_repository():
    return Route.objects.annotate(
        stop_count=Count('route_stop__stop'),
        stop_names=GroupConcat('route_stop__stop__name', separator=', ')
    ).values('route_id', 'stop_count', 'stop_names').order_by('-stop_count')



""" SELECT 
    rt.Route_id,
    COUNT(rs.Stop_id) AS stop_count
FROM Route rt
JOIN Route_stop rs ON rt.Route_id = rs.Route_id
GROUP BY rt.Route_id
ORDER BY stop_count DESC;
"""