import requests
import os
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime, timedelta

# Constants
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')
BASE_API_URL = f"https://api.weather.com/v2/pws/observations/current?format=json&units=e&apiKey={WEATHER_API_KEY}"

# Fetch data from the API
def fetch_weather_data(station_id):
    api_url = f"{BASE_API_URL}&stationId={station_id}"
    response = requests.get(api_url)
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API call failed with status code {response.status_code}")

# Insert data into the database
def insert_into_db(station_id):
    data = fetch_weather_data(station_id)
    observation = data['observations'][0]
    imperial = observation['imperial']

    # Use the PostgresHook with the connection ID you defined in the Airflow UI
    pg_hook = PostgresHook(postgres_conn_id="postgres_warehouse")

    insert_query = """
    INSERT INTO weather.observations (
        stationID, obsTimeUtc, obsTimeLocal, neighborhood, softwareType, country,
        solarRadiation, lon, realtimeFrequency, epoch, lat, uv, winddir, humidity,
        qcStatus, temp, heatIndex, dewpt, windChill, windSpeed, windGust, pressure,
        precipRate, precipTotal, elev, source_station_id
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    -- The API returns the latest observation, which is often unchanged since the
    -- previous 5-minute fetch; skip it instead of storing a duplicate.
    ON CONFLICT (stationid, obstimeutc) DO NOTHING;
    """

    pg_hook.run(insert_query, parameters=(
        observation['stationID'], observation['obsTimeUtc'], observation['obsTimeLocal'],
        observation['neighborhood'], observation['softwareType'], observation['country'],
        observation['solarRadiation'], observation['lon'], observation['realtimeFrequency'],
        observation['epoch'], observation['lat'], observation['uv'], observation['winddir'],
        observation['humidity'], observation['qcStatus'], imperial['temp'], imperial['heatIndex'],
        imperial['dewpt'], imperial['windChill'], imperial['windSpeed'], imperial['windGust'],
        imperial['pressure'], imperial['precipRate'], imperial['precipTotal'], imperial['elev'],
        station_id
    ))

# Airflow DAG definition
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(seconds=5),
}

dag = DAG(
    'weather_data_dag',
    default_args=default_args,
    description='Fetch weather data and insert into PostgreSQL',
    schedule_interval=timedelta(seconds=300),
    start_date=datetime(2023, 9, 24),
    catchup=False,
)

station_ids = ["KMOKANSA763", "KMOALDRI5"]  # Add more station IDs as needed

for station_id in station_ids:
    t = PythonOperator(
        task_id=f'insert_weather_data_{station_id}',
        python_callable=insert_into_db,
        op_args=[station_id],
        dag=dag,
    )

