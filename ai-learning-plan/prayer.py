"""Prayer times for New York City, ISNA angles (15/15), standard Asr."""
import math, datetime as dt
from zoneinfo import ZoneInfo
LAT,LON=40.7128,-74.0060
sin=lambda d:math.sin(math.radians(d)); cos=lambda d:math.cos(math.radians(d)); tan=lambda d:math.tan(math.radians(d))
def sun(jd):
    D=jd-2451545.0; g=(357.529+0.98560028*D)%360; q=(280.459+0.98564736*D)%360
    L=(q+1.915*sin(g)+0.020*sin(2*g))%360; e=23.439-0.00000036*D
    RA=math.degrees(math.atan2(cos(e)*sin(L),cos(L)))/15%24
    return math.degrees(math.asin(sin(e)*sin(L))), ((q/15-RA+12)%24)-12
def times(d,fa=15,ia=15,asrf=1):
    off=dt.datetime(d.year,d.month,d.day,12,tzinfo=ZoneInfo('America/New_York')).utcoffset().total_seconds()/3600
    jd0=d.toordinal()+1721424.5
    def noon(h): return 12+off-LON/15-sun(jd0+(h-off)/24)[1]
    def ang(a,h,s):
        dec=sun(jd0+(h-off)/24)[0]
        x=(-sin(a)-sin(LAT)*sin(dec))/(cos(LAT)*cos(dec)); return noon(h)+s*math.degrees(math.acos(x))/15
    def it(f,h):
        for _ in range(4): h=f(h)
        return h
    def asr(f,h):
        dec=sun(jd0+(h-off)/24)[0]; return ang(-math.degrees(math.atan(1/(f+tan(abs(LAT-dec))))),h,1)
    return dict(fajr=it(lambda h:ang(fa,h,-1),5),sunrise=it(lambda h:ang(0.833,h,-1),7),dhuhr=it(noon,12),asr=it(lambda h:asr(asrf,h),15),asrH=it(lambda h:asr(2,h),15.5),maghrib=it(lambda h:ang(0.833,h,1),17),isha=it(lambda h:ang(ia,h,1),18))
def f(h): m=round(h*60); return f"{(m//60-1)%12+1}:{m%60:02d}"
