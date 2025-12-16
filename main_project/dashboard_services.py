import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from bokeh.embed import components
from bokeh.models import ColumnDataSource, FactorRange
from bokeh.plotting import figure
from bokeh.transform import factor_cmap

from .repositories.company_repo import company_repo, company_repo_place
from .repositories.employee_repo import employee_repo
from .repositories.race_repo import race_repo
from .repositories.routes_repo import get_route_stop_repository
from .repositories.ticket_repo import ticket_race


def company_dash(company=None, min_price=None):
    qs = company_repo()
    if company and company != 'All':
        qs = qs.filter(name_company=company)
    if min_price:
        qs = qs.filter(avg_price__gte=min_price)

    df = pd.DataFrame(list(qs.values('name_company', 'avg_price')))

    if df.empty:
        return px.bar(title="No data available")

    fig = px.bar(df,
                 x='name_company',
                 y='avg_price',
                 title="Company Income more than average price",
                 labels={"name_company": "Company", "avg_price": "Income"})
    return fig

def company_dash2(company=None):
    qs = company_repo_place()
    if company and company != 'All':
        qs = qs.filter(name_company=company)
    df = pd.DataFrame(list(qs))

    if df.empty:
        return px.bar(title="No data available")

    df_long = df.melt(
        id_vars=['name_company'],
        value_vars=['avg_places', 'min_places', 'max_places'],
        var_name='metric',
        value_name='places'
    )

    fig = px.bar(
        df_long,
        x='name_company',
        y='places',
        color='metric',
        barmode='group',
        title="Vehicle Places per Company"
    )

    return fig

def employee_dash(min_vehicle=None):
    qs = employee_repo()
    if min_vehicle:
        qs = qs.filter(vehicle_count__gte=min_vehicle)
    df = pd.DataFrame(list(qs))
    if df.empty:
        return px.bar(title="No data available")

    df['full_name'] = df['surname'] + ' ' + df['name']
    fig = px.pie(df, values='vehicle_count', names='full_name',
                 title="Employees with more than settled count of vehicles")
    return fig

def race_dash(min_seats=None, max_seats=None):
    qs = race_repo()
    if min_seats is not None:
        qs = qs.filter(vehicle__place_amount__gte=min_seats)
    if max_seats is not None:
        qs = qs.filter(vehicle__place_amount__lte=max_seats)
    df = pd.DataFrame(list(qs))
    if df.empty:
        return px.scatter(title="No data available")

    fig=px.scatter(df, x='race_id', y='available', title="Available Seats per Race")
    return fig

def routes_dash(min_stops=None, max_stops=None):
    qs= get_route_stop_repository()
    if min_stops is not None:
        qs = qs.filter(stop_count__gte=min_stops)
    if max_stops is not None:
        qs = qs.filter(stop_count__lte=max_stops)
    df = pd.DataFrame(list(qs))
    if df.empty:
        return px.pie(title="No data available")
    fig=px.pie(df, names='route_id', values='stop_count', title="Stops per Route")
    return fig

def ticket_dash(top=None):
    qs = ticket_race()
    df = pd.DataFrame(list(qs))
    if df.empty:
        return px.bar(title="No data available")

    df_top = df.nlargest(top, 'income')

    fig = px.bar(df_top, x='race_id', y='income',
                     color='income',
                     title='Top Races by Income',
                     labels={'race_id': 'Race ID', 'income': 'Income'})
    return fig


def company_bokeh(company=None, min_price=None):
    qs = company_repo()
    if company and company != 'All':
        qs = qs.filter(name_company=company)
    if min_price:
        try:
            min_price = float(min_price)
            qs = qs.filter(avg_price__gte=min_price)
        except ValueError:
            pass

    df = pd.DataFrame(
        list(qs.values('name_company', 'avg_price'))
    )

    return df


def company_bokeh2(company=None):
    qs = company_repo_place()
    if company and company != 'All':
        qs = qs.filter(name_company=company)

    df = pd.DataFrame(list(qs))
    return df


def employee_bokeh():
    qs = employee_repo()
    df = pd.DataFrame(list(qs))

    return df


def race_bokeh():
    qs = race_repo()
    df = pd.DataFrame(list(qs))
    return df


def routes_bokeh():
    qs = get_route_stop_repository()
    df = pd.DataFrame(list(qs))
    return df


def ticket_bokeh(top=None):
    qs = ticket_race()
    df = pd.DataFrame(list(qs))

    if df.empty:
        return None

    top = int(top) if top else 2
    df_top = df.nlargest(top, 'income')

    df_top['race_id'] = df_top['race_id'].astype(str)
    df_top['income'] = pd.to_numeric(df_top['income'], errors='coerce').fillna(0)

    return df_top


