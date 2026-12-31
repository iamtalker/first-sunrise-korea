import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from sun import noon, rise

D = json.loads((ROOT / 'data/places.json').read_text(encoding='utf-8'))
PAGE = (ROOT / 'index.html').read_text(encoding='utf-8') + (ROOT / 'README.md').read_text(encoding='utf-8')
minute = lambda h: f'{int(round(float(h) * 60)) // 60:02}:{int(round(float(h) * 60)) % 60:02}'
# 한국천문연구원이 2026-12-28에 발표한 2027년 1월 1일 시각(뉴시스 기사에서 옮김)
KASI = {'독도': (37.2405, 131.8695, '07:26'), '간절곶': (35.359, 129.3608, '07:31'), '방어진': (35.4855, 129.436, '07:31'), '호미곶': (36.0769, 129.569, '07:32'),
        '해운대': (35.1587, 129.1604, '07:32'), '성산일출봉': (33.4581, 126.9425, '07:36'), '정동진': (37.69, 129.034, '07:39'), '서울': (37.5665, 126.978, '07:47'),
        '백령도': (37.966, 124.65, '07:57')}


def node():
    js = """const s=require('./sun.js'),D=require('./data/places.json'),o=[];
    for(let i=0;i<365;i++){const n=s.noon(2027,1,1)+i,w=s.first(n,D.coast),p=s.first(n,D.peaks);o.push([w[0],w[4],p[0],p[4],s.rise(n,37.5,127,600)])}console.log(JSON.stringify(o))"""
    return json.loads(subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, check=True, encoding='utf-8').stdout)


class Sunrise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = node()

    def test_same_minute_as_kasi(self):
        for k, (a, o, want) in KASI.items():
            self.assertEqual(minute(rise(noon(2027, 1, 1), a, o)), want, k)
        self.assertEqual(minute(rise(noon(2026, 12, 31), 34.07, 125.11, set=True)), '17:40')  # 가거도의 마지막 해넘이

    def test_height_as_kasi(self):
        """천문연: 100 m는 2분, 600 m는 5분, 1200 m는 7분가량 일찍"""
        t = [float(rise(noon(2027, 1, 1), 37.5, 127, h)) * 60 for h in (0, 100, 600, 1200)]
        self.assertEqual([round(t[0] - x) for x in t[1:]], [2, 5, 7])

    def test_javascript_agrees(self):
        for i, r in enumerate(self.js):
            self.assertAlmostEqual(r[4], float(rise(noon(2027, 1, 1) + i, 37.5, 127, 600)), delta=.1 / 3600)

    def test_few_points_stand_for_whole_coast(self):
        """바닷가 점 수천 개로 찾은 1등과, 페이지가 쓰는 수십 곳으로 찾은 1등이 같다"""
        for (name, t), r in zip(json.loads((ROOT / 'data/coast_winners.json').read_text(encoding='utf-8')), self.js):
            self.assertAlmostEqual(t, r[1], delta=.05 / 3600)
            self.assertEqual(name, r[0])

    def test_numbers_in_text(self):
        c = Counter(r[0] for r in self.js)
        self.assertEqual(sum(c.values()), 365)
        self.assertEqual((c['울산 간절곶'], len(c)), (27, 9))
        self.assertIn('27일', PAGE)
        self.assertEqual([self.js[i][0] for i in (0, 171)], ['울산 간절곶', '고성 현내'])
        self.assertEqual([self.js[i][2] for i in (0, 171)], ['신불산(울산)', '대청봉(설악산)'])

    def test_ephem(self):
        try:
            import ephem
        except ImportError:
            self.skipTest('ephem 없음')
        import datetime as dt
        for k in range(0, 365, 7):
            day = dt.datetime(2027, 1, 1) + dt.timedelta(k)
            for a, o in [(37.2405, 131.8695), (38.6, 128.35), (33.1, 126.27)]:
                ob = ephem.Observer()
                ob.lat, ob.lon, ob.pressure, ob.horizon, ob.date = str(a), str(o), 0, '-0:50', day - dt.timedelta(hours=9)
                t = ob.next_rising(ephem.Sun(), use_center=True).datetime() + dt.timedelta(hours=9)
                self.assertLess(abs((t - day).total_seconds() - float(rise(noon(2027, 1, 1) + k, a, o)) * 3600), 2)


if __name__ == '__main__':
    unittest.main()
