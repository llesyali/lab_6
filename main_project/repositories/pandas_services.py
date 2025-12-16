import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("mysql+pymysql://root:llesya2006@localhost/Transport_ready")


df_race_route = pd.read_sql("""
SELECT rc.Race_id, rt.Length
FROM Race rc
JOIN Route rt ON rc.Route_id = rt.Route_id
""", engine)

longest_route = pd.DataFrame(df_race_route[df_race_route['Length'] == df_race_route['Length'].max()])
shortest_route = df_race_route[df_race_route['Length'] == df_race_route['Length'].min()]
print(f"longest route:\n{longest_route}")
print(f"shortest route: \n{shortest_route}")


df_tickets = pd.read_sql("""
SELECT t.Price, r.Race_id, rt.Route_id, c.Name_company
FROM Ticket t
JOIN Race r ON t.Race_id = r.Race_id
JOIN Route rt ON r.Route_id = rt.Route_id
JOIN Vehicle v ON r.Vehicle_id = v.Vehicle_id
JOIN Company c ON v.Company_id = c.Company_id
""", engine)

top5_expensive_races = (
    df_tickets.groupby(['Race_id', 'Route_id', 'Name_company'
                                               ''])['Price']
    .mean()
    .reset_index()
    .sort_values(by='Price', ascending=False)
    .head(1)
)

print(f"top-5: \n {top5_expensive_races}")

price_stats = {
    'mean': df_tickets['Price'].mean(),
    'median': df_tickets['Price'].median(),
    'min': df_tickets['Price'].min(),
    'max': df_tickets['Price'].max()
}
print(price_stats)

company_avg = df_tickets.groupby('Name_company')['Price'].mean().reset_index()
company_sum = df_tickets.groupby('Name_company')['Price'].sum().reset_index()

print(f"avg price of a ticket in a company:\n {company_avg}")
print(f"income in a company:\n {company_sum}")
