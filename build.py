"""본토 바닷가와 봉우리 가운데 한 번이라도 1등이 될 수 있는 곳만 골라 data/places.json에 적는다.

    python build.py adm.geojson work/peaks.json
adm.geojson은 vuski/admdongkor의 행정동 경계, peaks.json은 Overpass API의
[out:json];node[natural=peak][ele](33.0,126.0,38.7,132.0);out; 결과다. numpy와 shapely가 필요하다.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from sun import noon, rise

HERE = Path(__file__).parent
LABEL = {'서생면': '울산 간절곶', '일산동': '울산 대왕암', '구룡포읍': '포항 구룡포', '호미곶면': '포항 호미곶면', '기성면': '울진 기성', '죽변면': '울진 죽변',
         '원덕읍': '삼척 원덕', '강동면': '강릉 정동진 남쪽', '현내면': '고성 현내'}
WHERE = {'신불산': '울산', '대청봉': '설악산', '응봉산': '삼척', '청옥산': '동해·삼척', '백암산': '울진'}
DAYS = [noon(2027, 1, 1) + i for i in range(365)]


def winners(lat, lon, height=0):
    """날마다 가장 먼저 해가 뜨는 곳의 번호"""
    return [int(np.argmin(rise(d, lat, lon, height))) for d in DAYS]


def main(adm, peaks):
    feats = json.loads(Path(adm).read_text(encoding='utf-8'))['features']
    shapes = [shapely.geometry.shape(f['geometry']) for f in feats]
    names = [f['properties']['adm_nm'].split()[-1] for f in feats]
    parts = shapely.get_parts(shapely.union_all(shapes, grid_size=1e-6))
    land = max(parts, key=lambda p: p.area)  # 다리로 이어진 섬은 빠진다
    xy = shapely.get_coordinates(land.exterior)
    xy = xy[xy[:, 0] > 128.2]
    win = winners(xy[:, 1], xy[:, 0])
    hull = {tuple(p) for p in shapely.get_coordinates(shapely.convex_hull(shapely.multipoints(xy))) if p[0] > 128.3}
    coast = []
    for x, y in sorted(hull | {tuple(xy[i]) for i in win}):
        n = names[int(np.argmin(shapely.distance(shapes, shapely.Point(x, y))))]
        coast.append([LABEL.get(n, n), round(y, 6), round(x, 6)])

    shapely.prepare(land)
    top = []
    for e in json.loads(Path(peaks).read_text(encoding='utf-8'))['elements']:
        n, h = e['tags'].get('name:ko') or e['tags'].get('name'), re.match(r'\s*(\d+(\.\d+)?)', e['tags']['ele'].replace(',', ''))
        if n and h and 400 < float(h[1]) <= 1950 and shapely.contains_xy(land, e['lon'], e['lat']):
            # 신불산은 OSM에 1,209 m로 적혀 있으나 1,159 m로 적은 자료도 있어 낮은 쪽을 쓴다. 어느 쪽이든 1등은 같다
            top.append([n, e['lat'], e['lon'], 1159 if n == '신불산' else float(h[1])])
    a = np.array([t[1:] for t in top])
    best = sorted(set(winners(a[:, 0], a[:, 1], a[:, 2])))
    outline = [shapely.simplify(p, .006 if p.area > .01 else .002).exterior for p in parts if p.area > .0008 or p.bounds[0] > 130]
    out = {'coast': coast, 'peaks': [[f'{top[i][0]}({WHERE[top[i][0]]})', round(top[i][1], 5), round(top[i][2], 5), round(top[i][3])] for i in best],
           'shape': [r for r in ([[round(x, 3), round(y, 3)] for x, y in shapely.get_coordinates(o)] for o in outline) if len(r) > 3]}
    (HERE / 'data/places.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (HERE / 'data/coast_winners.json').write_text(json.dumps([[LABEL.get(names[int(np.argmin(shapely.distance(shapes, shapely.Point(*xy[i]))))], '?'), round(float(rise(d, xy[i, 1], xy[i, 0])), 6)] for d, i in zip(DAYS, win)], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(len(xy), '점 가운데', len(coast), '곳,', len(top), '봉우리 가운데', len(best), '곳')


if __name__ == '__main__':
    main(*sys.argv[1:])
