# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("weather")

from haikx.localization import tr
import datetime
import time
from datetime import timedelta

import aiohttp
import pytz

from .. import LOGS, async_searcher, get_string, kvdb, haikx_cmd


async def get_timezone(offset_seconds, use_utc=False):
    offset = timedelta(seconds=offset_seconds)
    hours, remainder = divmod(offset.seconds, 3600)
    sign = "+" if offset.total_seconds() >= 0 else "-"
    timezone = "UTC" if use_utc else "GMT"
    if use_utc:
        for m in pytz.all_timezones:
            tz = pytz.timezone(m)
            now = datetime.datetime.now(tz)
            if now.utcoffset() == offset:
                return f"{m} ({timezone}{sign}{hours:02d})"
    else:
        for m in pytz.all_timezones:
            tz = pytz.timezone(m)
            if m.startswith("Australia/"):
                now = datetime.datetime.now(tz)
                if now.utcoffset() == offset:
                    return f"{m} ({timezone}{sign}{hours:02d})"
        for m in pytz.all_timezones:
            tz = pytz.timezone(m)
            now = datetime.datetime.now(tz)
            if now.utcoffset() == offset:
                return f"{m} ({timezone}{sign}{hours:02d})"
        return tr("s_weather_11")

async def getWindinfo(speed: str, degree: str) -> str:
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    ix = round(degree / (360.00 / len(dirs)))
    kmph = str(float(speed) * 3.6) + " km/h"
    return f"[{dirs[ix % len(dirs)]}] {kmph}"

async def get_air_pollution_data(latitude, longitude, api_key):
    url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={latitude}&lon={longitude}&appid={api_key}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            data = await response.json()
            if "list" in data:
                air_pollution = data["list"][0]
                return air_pollution
            else:
                return None


@haikx_cmd(pattern="weather ?(.*)")
async def weather(event):
    if event.fwd_from:
        return
    msg = await event.eor(get_string("com_1"))
    x = kvdb.get_key("OPENWEATHER_API")
    if x is None:
        await event.eor(
            tr("s_weather_3"),
            time=8,
        )
        return
    input_str = event.pattern_match.group(1)
    if not input_str:
        await event.eor(tr("s_weather_4"), time=5)
        return
    elif input_str == "butler":
        await event.eor(tr("s_weather_5"), time=5)
    sample_url = f"https://api.openweathermap.org/data/2.5/weather?q={input_str}&APPID={x}&units=metric"
    try:
        response_api = await async_searcher(sample_url, re_json=True)
        if response_api["cod"] == 200:
            country_time_zone = int(response_api["timezone"])
            tz = f"{await get_timezone(country_time_zone)}"
            sun_rise_time = int(response_api["sys"]["sunrise"]) + country_time_zone
            sun_set_time = int(response_api["sys"]["sunset"]) + country_time_zone
            await msg.edit(
                tr("s_weather_1", p0=response_api['name'], p1=response_api['sys']['country'], p2=response_api['weather'][0]['description'], p3=tz, p4=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(sun_rise_time)), p5=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(sun_set_time)), p6=await getWindinfo(response_api['wind']['speed'], response_api['wind']['deg']), p7=response_api['main']['temp'], p8=response_api['main']['feels_like'], p9=response_api['main']['temp_min'], p10=response_api['main']['temp_max'], p11=response_api['main']['pressure'], p12=response_api['main']['humidity'], p13=response_api['visibility'], p14=response_api['clouds']['all'])
            )
        else:
            await msg.edit(response_api["message"])
    except Exception as e:
        await event.eor(tr("s_weather_6", p0=str(e)), time=5)


@haikx_cmd(pattern="air ?(.*)")
async def air_pollution(event):
    if event.fwd_from:
        return
    msg = await event.eor(get_string("com_1"))
    x = kvdb.get_key("OPENWEATHER_API")
    if x is None:
        await event.eor(
            tr("s_weather_3"),
            time=8,
        )
        return
    input_str = event.pattern_match.group(1)
    if not input_str:
        await event.eor(tr("s_weather_7"), time=5)
        return
    if input_str.lower() == "perth":
        geo_url = f"https://geocode.xyz/perth%20au?json=1"
    else:
        geo_url = f"https://geocode.xyz/{input_str}?json=1"
    geo_data = await async_searcher(geo_url, re_json=True)
    try:
        longitude = geo_data["longt"]
        latitude = geo_data["latt"]
    except KeyError as e:
        LOGS.info(e)
        await event.eor(tr("s_weather_8"), time=5)
        return
    try:
        city = geo_data["standard"]["city"]
        prov = geo_data["standard"]["prov"]
    except KeyError as e:
        LOGS.info(e)
        await event.eor(tr("s_weather_9"), time=5)
        return
    air_pollution_data = await get_air_pollution_data(latitude, longitude, x)
    if air_pollution_data is None:
        await event.eor(
            tr("s_weather_10"), time=5
        )
        return
    await msg.edit(
        tr("s_weather_2", p0=city, p1=prov, p2=air_pollution_data['main']['aqi'], p3=air_pollution_data['components']['co'], p4=air_pollution_data['components']['no'], p5=air_pollution_data['components']['no2'], p6=air_pollution_data['components']['o3'], p7=air_pollution_data['components']['so2'], p8=air_pollution_data['components']['nh3'], p9=air_pollution_data['components']['pm2_5'], p10=air_pollution_data['components']['pm10'])
    )
