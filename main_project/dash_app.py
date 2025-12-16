from django_plotly_dash import DjangoDash
from dash import html, dcc, Output, Input
from main_project.dashboard_services import *
from main_project.models import *

companies = Company.objects.values_list("name_company", flat=True)
dropdown_options = [{'label': 'All', 'value': 'All'}] + [
    {'label': c, 'value': c} for c in companies
]


app = DjangoDash("MyDashboard")

app.layout = html.Div([

    html.Div([
        html.Label("Min average price"),
        dcc.Slider(id='price-slider', min=0, max=3000, step=200, value=0),

        html.Label("company"),
        dcc.Dropdown(id='company-dropdown', options=dropdown_options, value='All'),
        dcc.Graph(id="graph-income"),
        ], style={'width': '50%', 'display': 'inline-block'}),

    html.Div([
        html.Label("company"),
        dcc.Dropdown(id='company-dropdown2', options=dropdown_options, value='All'),
        dcc.Graph(id="company-graph"),
    ], style={'width': '50%', 'display': 'inline-block'}),

html.Div([
        html.Label("count of vehicles"),
        dcc.Slider(id='vehicle-slider', min=0, max=10, step=1, value=0),
    dcc.Graph(id="graph-employees"),
    ], style={'width': '50%', 'display': 'inline-block'}),

    html.Div([
        dcc.Input(id='input_top',
            placeholder='Enter a value...',
            type='number',
            value='0'
        ),
    dcc.Graph(id="graph-race"),
    ], style={'width': '50%', 'display': 'inline-block'}),

    html.Div([
            html.Label("count of stops"),
            dcc.RangeSlider(id='stop-rangeslider',min=0, max=20, step=1,
                            marks={i: f'{i}' for i in range(0, 20,2)}, value=[0,2]),
        dcc.Graph(id="graph-routes"),
        ], style={'width': '70%', 'display': 'inline-block'}),


html.Div([
    dcc.RangeSlider(
        id='available-range-slider',
        min=0,max=100,
        step=1,value=[0, 50],
        marks={i: str(i) for i in range(0, 101, 10)},
        tooltip={"placement": "bottom", "always_visible": True}
    ),
    dcc.Graph(id="graph-places"),
], style={'width': '70%', 'display': 'inline-block', 'padding': '20px', 'vertical-align': 'top'})


], style={'width': '100%', 'height': '100v%'})

@app.callback(
    Output('graph-income', 'figure'),
    Output("company-graph", "figure"),
    Output("graph-employees", "figure"),
    Output("graph-race", "figure"),
    Output("graph-routes", "figure"),
    Output("graph-places", "figure"),

    Input('company-dropdown', 'value'),
    Input('price-slider', 'value'),
    Input('company-dropdown2', 'value'),
    Input('vehicle-slider', 'value'),
    Input('input_top', 'value'),
    Input('stop-rangeslider', 'value'),
    Input('available-range-slider', 'value'),

)
def update_all_graphs(selected_company, min_price, selected_company_2, v_count, top,stop_count, seats):
    fig_company=company_dash(company=selected_company, min_price=min_price)
    fig_company2=company_dash2(company=selected_company_2)
    fig_employee=employee_dash(min_vehicle=v_count)
    fig_top=ticket_dash(top=top)

    if stop_count is not None:
        min_stop, max_stop = stop_count
    else:
        min_stop, max_stop = None, None

    fig_stops = routes_dash(min_stops=min_stop, max_stops=max_stop)

    if seats is not None:
        min_seats, max_seat = seats
    else:
        min_seats, max_seat = None, None

    fig_race=race_dash(min_seats=min_seats, max_seats=max_seat)
    return fig_company, fig_company2, fig_employee, fig_top, fig_stops, fig_race