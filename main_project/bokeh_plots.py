from cmath import pi
import pandas as pd
from bokeh.palettes import Viridis256
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource, FactorRange, LinearColorMapper, ColorBar
from bokeh.transform import factor_cmap, cumsum, linear_cmap
from bokeh.models import HoverTool

from .dashboard_services import company_bokeh, company_bokeh2, employee_bokeh, race_bokeh, routes_bokeh, ticket_bokeh
from .repositories.company_repo import *

def company_dashboard_components(request):
    company_filter = request.GET.get('company', 'All')
    min_price_filter = request.GET.get('min_price', None)

    df = company_bokeh(company=company_filter, min_price=min_price_filter)
    if df.empty:
        df = pd.DataFrame({'name_company': [], 'avg_price': []})

    source = ColumnDataSource(df)
    p = figure(
        x_range=df['name_company'].tolist(),
        title="Company income more than average price",
        width=700,
        height=400
    )
    p.vbar(x='name_company', top='avg_price', width=0.6, source=source)
    script, div = components(p)

    companies = ["All"] + list(Company.objects.values_list("name_company", flat=True).distinct())


    return {
        'script': script,
        'div': div,
        'current_filter': company_filter,
        'companies': companies,
        'min_price_filter': min_price_filter
    }

def company2_dashboard_components(request):
    company_filter = request.GET.get('company2', 'All')

    df = company_bokeh2(company=company_filter)
    if df.empty:
        p_empty = figure(title="No data available", height=300)
        script, div = components(p_empty)
        return {
            'script': script,
            'div': div,
            'current_filter': company_filter,
            'companies': ['All']
        }

    df_long = df.melt(
        id_vars=['name_company'],
        value_vars=['avg_places', 'min_places', 'max_places'],
        var_name='metric',
        value_name='places'
    )

    companies = ['All'] + list(company_repo_place().values_list('name_company', flat=True).distinct())
    metrics = ['avg_places', 'min_places', 'max_places']
    companies_in_df = df_long['name_company'].unique()
    x = [(company, metric) for company in companies_in_df for metric in metrics]
    counts = df_long.set_index(['name_company', 'metric']).reindex(x, fill_value=0)['places'].tolist()

    source = ColumnDataSource(data=dict(x=x, counts=counts))
    palette = ["#718dbf", "#e84d60", "#c9d9d3"]

    p = figure(x_range=FactorRange(*x), height=400, title="Vehicle Places per Company", toolbar_location=None, tools="")
    p.vbar( x='x', top='counts', width=0.8, source=source, line_color="white",
        fill_color=factor_cmap('x', palette=palette, factors=metrics, start=1, end=2))
    p.y_range.start = 0
    p.x_range.range_padding = 0.05
    p.xaxis.major_label_orientation = 1

    script, div = components(p)

    return {
        'script': script,
        'div': div,
        'current_filter': company_filter,
        'companies': companies
    }

def employee_dashboard_components():
    df= employee_bokeh()
    if df.empty:
        p_empty = figure(title="No data available", height=500)
        return components(p_empty)

    df['full_name'] = df['surname'] + ' ' + df['name']
    df_grouped = df[['full_name', 'vehicle_count']].copy()
    df_grouped['angle'] = df_grouped['vehicle_count'] / df_grouped['vehicle_count'].sum() * 2 * pi
    colors = ['orange', 'grey', 'purple', 'green', 'blue']
    df_grouped['color'] = [colors[i % len(colors)] for i in range(len(df_grouped))]

    source = ColumnDataSource(df_grouped)

    p = figure(height=600, title="Employees with more than settled count of vehicles",
               toolbar_location=None, tools="hover", tooltips="@full_name: @vehicle_count")

    p.wedge(x=0, y=1, radius=1,
            start_angle=cumsum('angle', include_zero=True),
            end_angle=cumsum('angle'),
            line_color="white", fill_color='color', source=source)

    script, div = components(p)
    return script, div

def race_dashboard_components():
    df=race_bokeh()
    if df.empty:
        p_empty = figure(title="No data available", height=300)
        return components(p_empty)

    source = ColumnDataSource(df)

    p = figure(title="Available Seats per Race", x_axis_label='Race ID', y_axis_label='Available')
    p.circle(x='race_id', y='available', size=10, color='blue', source=source)

    script, div = components(p)
    return script, div

def routes_dashboard_components():
    df= routes_bokeh()
    if df.empty:
        p_empty = figure(title="No data available", height=600)
        return components(p_empty)

    df_grouped = df[['route_id', 'stop_count']]
    df_grouped['angle'] = df_grouped['stop_count'] / df_grouped['stop_count'].sum() * 2 * pi
    colors = ['orange', 'grey', 'purple', 'green', 'blue']
    df_grouped['color'] = [colors[i % len(colors)] for i in range(len(df_grouped))]

    source = ColumnDataSource(df_grouped)

    p = figure(height=600, title="Stops per Route", toolbar_location=None, tools="hover",
               tooltips="@route_id: @stop_count")
    p.wedge(x=0, y=1, radius=1, start_angle=cumsum('angle', include_zero=True),
            end_angle=cumsum('angle'),
            line_color="white", fill_color='color', source=source)

    script, div = components(p)
    return script, div

def ticket_dashboard_components(request):
    top_filter = int(request.GET.get('top_races', 2))
    df = ticket_bokeh(top=top_filter)

    if df is None or df.empty:
        p_empty = figure(title="No data available", height=300)
        script, div = components(p_empty)
        return {'script': script, 'div': div, 'top_filter': top_filter}


    mapper = linear_cmap(field_name='income', palette=Viridis256, low=df['income'].min(), high=df['income'].max())

    source = ColumnDataSource(df)
    p = figure(
        x_range=list(df['race_id']),
        height=400,
        title='Top Races by Income',
        toolbar_location=None,
        tools=""
    )

    p.vbar(x='race_id', top='income', width=0.8, source=source, color=mapper)
    p.xaxis.axis_label = 'Race ID'
    p.yaxis.axis_label = 'Income'
    p.xgrid.grid_line_color = None

    color_mapper = LinearColorMapper(palette=Viridis256,
                                     low=df['income'].min(),
                                     high=df['income'].max())

    color_bar = ColorBar(color_mapper=color_mapper,
                         location=(0, 0),
                         label_standoff=12,
                         title='Income')

    p.add_layout(color_bar, 'right')

    hover = HoverTool(tooltips=[("Race ID", "@race_id"), ("Income", "@income")])
    p.add_tools(hover)

    script, div = components(p)
    return {'script': script, 'div': div, 'top_filter': top_filter}