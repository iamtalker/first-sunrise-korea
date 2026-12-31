// 해 뜨는 시각. sun.py와 같은 식을 따로 옮긴 것으로, test/가 둘을 견준다.
const R = Math.PI / 180, ALT = -50 / 60, DIP = 0.0353;
function sun(jd) {
  const t = (jd + 69 / 86400 - 2451545) / 36525, l0 = 280.46646 + t * (36000.76983 + .0003032 * t), m = (357.52911 + t * (35999.05029 - .0001537 * t)) * R;
  const c = (1.914602 - t * .004817) * Math.sin(m) + (.019993 - .000101 * t) * Math.sin(2 * m) + .000289 * Math.sin(3 * m), om = (125.04 - 1934.136 * t) * R;
  const lam = (l0 + c - .00569 - .00478 * Math.sin(om)) * R, eps = (23.4392911 - .0130042 * t + .00256 * Math.cos(om)) * R;
  const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)) / R, u = (jd - 2451545) / 36525;
  return [Math.asin(Math.sin(eps) * Math.sin(lam)), 280.46061837 + 360.98564736629 * (jd - 2451545) + .000387933 * u * u - ra];
}
const wrap = x => ((x + 180) % 360 + 360) % 360 - 180;
/** 한국시 y년 m월 d일 정오의 율리우스일 */
const noon = (y, m, d) => Date.UTC(y, m - 1, d) / 864e5 + 2440587.5 + .5 - 9 / 24;
/** 해가 뜨는 때를 한국시 0시부터의 시간으로 돌려준다. height는 해발고도(m) */
function rise(day, lat, lon, height = 0) {
  const h0 = (ALT - DIP * Math.sqrt(height)) * R;
  let jd = day;
  for (let i = 0; i < 6; i++) {
    const [dec, gha] = sun(jd), H = Math.acos((Math.sin(h0) - Math.sin(lat * R) * Math.sin(dec)) / (Math.cos(lat * R) * Math.cos(dec))) / R;
    jd += (-H - wrap(gha + lon)) / 360.98564736629 * 1.0027379;
  }
  return (jd - day) * 24 + 12;
}
/** 여러 곳 가운데 가장 먼저 뜨는 곳: [이름, 위도, 경도, 높이, 시각] */
const first = (day, places) => places.map(p => [p[0], p[1], p[2], p[3] || 0, rise(day, p[1], p[2], p[3])]).reduce((a, b) => b[4] < a[4] ? b : a);
if (typeof module !== 'undefined') module.exports = { rise, noon, first };
