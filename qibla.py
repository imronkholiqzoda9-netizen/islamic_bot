import math
import requests

# Координатҳои Каъба дар Макка
KAABA_LAT = math.radians(21.4225)
KAABA_LON = math.radians(39.8262)

def calculate_qibla(user_lat, user_lon):
    """Ҳисоби математикии градуси Қибла"""
    user_lat_rad = math.radians(user_lat)
    user_lon_rad = math.radians(user_lon)
    
    delta_lon = KAABA_LON - user_lon_rad
    
    y = math.sin(delta_lon)
    x = math.cos(user_lat_rad) * math.tan(KAABA_LAT) - math.sin(user_lat_rad) * math.cos(delta_lon)
    
    qibla_angle = math.atan2(y, x)
    qibla_degrees = math.degrees(qibla_angle)
    
    return (qibla_degrees + 360) % 360

def get_prayer_times(city="Dushanbe", country="Tajikistan"):
    """Гирифтани вақтҳои намоз аз API"""
    try:
        url = f"http://api.aladhan.com/v1/timingsByCity?city={city}&country={country}&method=3"
        response = requests.get(url).json()
        timings = response['data']['timings']
        return timings
    except Exception as e:
        return None