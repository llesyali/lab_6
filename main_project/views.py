import time
from concurrent.futures import ThreadPoolExecutor

import plotly.graph_objects as go
from django.db import connection
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView

from django.shortcuts import render
from .bokeh_plots import *

def dashboard_view(request):
    company2_data = company2_dashboard_components(request)
    script1 = company2_data['script']
    div1 = company2_data['div']
    company_data = company_dashboard_components(request)
    script2 = company_data['script']
    div2 = company_data['div']
    script3, div3=employee_dashboard_components()
    script4, div4=race_dashboard_components()
    script5, div5=routes_dashboard_components()
    ticket_data = ticket_dashboard_components(request)
    script6 = ticket_data['script']
    div6 = ticket_data['div']
    top_races_filter = ticket_data['top_filter']


    return render(request, "bokeh_dashboard.html", {
        "script1": script1,
        "div1": div1,
        "script2": script2,
        "div2": div2,
        "script3": script3,
        "div3": div3,
        "script4": script4,
        "div4": div4,
        "script5": script5,
        "div5": div5,
        "script6": script6,
        "div6": div6,

        "company_filter": company_data['current_filter'],
        "companies": company_data['companies'],
        "min_price_filter": company_data.get('min_price_filter', ''),

        "company2_filter": company2_data['current_filter'],
        "companies2": company2_data['companies'],

        "top_races_filter": top_races_filter
    })


def dashboard(request):
    return render(request, "dashboard.html")

def one_query():
    start = time.perf_counter()

    with connection.cursor() as cursor:
        cursor.execute("SELECT * from Employee where Employee_id < 100 order by Surname limit 5;")
        cursor.fetchone()

    duration = time.perf_counter() - start
    return duration

def parallel_query(w=None, quries=200):
    results = []
    Executor = ThreadPoolExecutor

    if w is None:
        w = [2 ** k for k in range(0, 10) if 2 ** k <= 128]

    for i in w:
        max_w = min(i, quries)

        start_total = time.perf_counter()

        with Executor(max_workers=max_w) as executor:
            futures = [executor.submit(one_query) for _ in range(quries)]
            durations = [f.result() for f in futures]

        total_time = time.perf_counter() - start_total
        avg_query_time = sum(durations) / len(durations) if durations else 0

        results.append({
            "employees": i,
            "total_time": total_time,
            "avg_query_time": avg_query_time,
        })

    df = pd.DataFrame(results)
    return df

def parallel_dashboard(request):
    w_raw = request.GET.get("workers")

    if w_raw:
        parts = w_raw.split(",")
        w = [int(p) for p in parts]
    else:
        w = [2 ** k for k in range(0, 10) if 2 ** k <= 128]

    df = parallel_query(w=w, quries=200)

    fig_total = go.Figure()
    fig_total.add_trace(go.Scatter( x=df['employees'], y=df['total_time'], mode='lines+markers', name='Total Time (sec)'
    ))
    fig_total.update_layout(title=f"Execution time",  xaxis_title="Threads", yaxis_title="Time (sec)", hovermode="x unified"
    )
    graph_total = fig_total.to_html(full_html=False, include_plotlyjs='cdn')

    fig_avg = go.Figure()
    fig_avg.add_trace(go.Scatter(x=df['employees'], y=df['avg_query_time'],mode='lines+markers',name='Avg Query Time',marker=dict(color='red')
    ))
    fig_avg.update_layout(
        title=f"Average request duration",
        xaxis_title="Threads",
        yaxis_title="Average request duration (sec)",
        hovermode="x unified"
    )
    graph_avg = fig_avg.to_html(full_html=False, include_plotlyjs=False)

    return render(
        request,
        "parallel_dashboard.html",
        {
            "graph_total": graph_total,
            "graph_avg": graph_avg,
            "df": df.to_html(classes="table table-striped"),
            "current_employees": w_raw if w_raw else ",".join(map(str, w)),
        }
    )

class  BaseViewSet(viewsets.ModelViewSet):
    repository=None
    serializer_class=None

    def list(self,request):
        data=self.repository.get_all()
        serializer=self.serializer_class(data,many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        obj = self.repository.get_by_id(pk)
        if obj:
            serializer = self.serializer_class(obj)
            return Response(serializer.data)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def create(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self,request,pk=None):
        obj=self.repository.delete(pk)
        if obj:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_404_NOT_FOUND)


from main_project.repositories.repomanager import Repository_manager
from .serializers import *

repo=Repository_manager()

class Route_stopViewSet(BaseViewSet):
    repository=repo.route_stop
    serializer_class=Route_stopSerializer
    queryset=Route_stop.objects.all()

class RouteViewSet(BaseViewSet):
    repository = repo.route
    serializer_class = RouteSerializer
    queryset = Route.objects.all()

class CompanyViewSet(BaseViewSet):
    repository = repo.company
    serializer_class = CompanySerializer
    queryset = Company.objects.all()

class StopViewSet(BaseViewSet):
    repository = repo.stop
    serializer_class = StopSerializer
    queryset = Stop.objects.all()

class EmployeeViewSet(BaseViewSet):
    repository = repo.employee
    serializer_class = EmployeeSerializer
    queryset = Employee.objects.all()

class DirectorViewSet(BaseViewSet):
    repository = repo.director
    serializer_class = DirectorSerializer
    queryset = Director.objects.all()

class VehicleViewSet(BaseViewSet):
    repository = repo.vehicle
    serializer_class = VehicleSerializer
    queryset = Vehicle.objects.all()

class TicketViewSet(BaseViewSet):
    repository = repo.ticket
    serializer_class = TicketSerializer
    queryset = Ticket.objects.all()

class Vehicle_employeeViewSet(BaseViewSet):
    repository = repo.vehicle_employee
    serializer_class = Vehicle_employeeSerializer
    queryset = Vehicle_employee.objects.all()

class RaceViewSet(BaseViewSet):
    repository = repo.race
    serializer_class = RaceSerializer
    queryset = Race.objects.all()


class TicketReportView(APIView):
    def get(self, request):
        tickets = Ticket.objects.all()
        total_tickets = tickets.count()
        total_income = sum(ticket.price for ticket in tickets)

        report = {
            "total_tickets": total_tickets,
            "total_income": total_income,
            "average_price": total_income / total_tickets if total_tickets > 0 else 0
        }

        return Response(report, status=status.HTTP_200_OK)