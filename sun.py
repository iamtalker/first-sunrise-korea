"""해 뜨는 시각. 해의 자리는 Meeus의 간단한 식(오차 0.01도 안팎)으로 구한다."""
import numpy as np
R = np.pi / 180
ALT = -50 / 60          # 해 중심이 지평선 아래 50분(굴절 34분 + 해 반지름 16분)일 때를 해돋이로 본다. 천문연 발표와 같다


def sun(jd):
    """율리우스일(세계시) -> 적위, 그리니치에서 본 해의 시각각(도)"""
    t = (jd + 69 / 86400 - 2451545) / 36525
    l0 = 280.46646 + t * (36000.76983 + .0003032 * t)
    m = (357.52911 + t * (35999.05029 - .0001537 * t)) * R
    c = (1.914602 - t * .004817) * np.sin(m) + (.019993 - .000101 * t) * np.sin(2 * m) + .000289 * np.sin(3 * m)
    om = (125.04 - 1934.136 * t) * R
    lam = (l0 + c - .00569 - .00478 * np.sin(om)) * R
    eps = (23.4392911 - .0130042 * t + .00256 * np.cos(om)) * R
    ra = np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam)) / R
    dec = np.arcsin(np.sin(eps) * np.sin(lam))
    gst = 280.46061837 + 360.98564736629 * (jd - 2451545) + .000387933 * ((jd - 2451545) / 36525) ** 2
    return dec, (gst - ra + 180) % 360 - 180


def rise(day, lat, lon, height=0, dip=0.0353, set=False):
    """day: 그날 한국시 정오의 율리우스일(정수 + 0.625 - 0.5). 돌려주는 값은 한국시 0시부터의 시간."""
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    h0 = (ALT - dip * np.sqrt(height)) * R
    jd = np.full(np.broadcast(lat, lon, np.asarray(height)).shape, day, float)
    s = 1 if set else -1
    for _ in range(6):
        dec, gha = sun(jd)
        H = np.arccos((np.sin(h0) - np.sin(lat * R) * np.sin(dec)) / (np.cos(lat * R) * np.cos(dec))) / R
        jd = jd + (s * H - ((gha + lon + 180) % 360 - 180)) / 360.98564736629 * 1.0027379
    return (jd - day) * 24 + 12


def noon(y, m, d):
    import datetime as dt
    return dt.date(y, m, d).toordinal() + 1721424.5 + 0.5 - 9 / 24


hm = lambda h: f'{int(h):02}:{int(h * 60 % 60):02}:{int(h * 3600 % 60):02}'
