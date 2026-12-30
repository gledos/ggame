"""Material Design 3 的 HCT 颜色：色相、彩度取自 CAM16，色调就是 L*。照 material-color-utilities 的公式。"""
from math import atan2, copysign, cos, degrees, exp, hypot, pi, radians, sin, sqrt

XYZ = ((.41233895, .35762064, .18051042), (.2126, .7152, .0722), (.01932141, .11916382, .95034478))
CONE = ((.401288, .650173, -.051461), (-.250268, 1.204414, .045854), (-.002079, .048952, .953127))


def times(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def inverse(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return [[n / det for n in row] for row in (
        (e * i - f * h, c * h - b * i, b * f - c * e),
        (f * g - d * i, a * i - c * g, c * d - a * f),
        (d * h - e * g, b * g - a * h, a * e - b * d))]


def luminance(tone):
    return 100 * (((tone + 16) / 116) ** 3 if tone > 8 else tone / 903.2963)


# 标准观察条件：D65 白点，周围亮度为色调 50。
ADAPT = 200 / pi * luminance(50) / 100
WHITE = times(CONE, (95.047, 100, 108.883))
LEVEL = 1 - 1 / 3.6 * exp((-ADAPT - 42) / 92)
SCALE = [LEVEL * 100 / n + 1 - LEVEL for n in WHITE]
K = 1 / (5 * ADAPT + 1)
FL = K ** 4 * ADAPT + .1 * (1 - K ** 4) ** 2 * (5 * ADAPT) ** (1 / 3)
N = luminance(50) / 100
NBB = .725 / N ** .2
POWER = .69 * (1.48 + sqrt(N))
CHROMA = (1.64 - .29 ** N) ** .73


def adapt(vector):
    return [copysign(400 * q / (q + 27.13), v) for v in vector for q in [(FL * abs(v) / 100) ** .42]]


def achromatic(r, g, b):
    return (40 * r + 20 * g + b) / 20 * NBB


AW = achromatic(*adapt(d * n for d, n in zip(SCALE, WHITE)))


def eccentricity(hue):
    return .25 * (cos(radians(hue) + 2) + 3.8) * 50000 / 13 * NBB


def hct(red, green, blue):
    linear = [100 * (n / 12.92 if n <= .04045 else ((n + .055) / 1.055) ** 2.4)
              for n in (red / 255, green / 255, blue / 255)]
    xyz = times(XYZ, linear)
    r, g, b = adapt(d * n for d, n in zip(SCALE, times(CONE, xyz)))
    x, y = (11 * r - 12 * g + b) / 11, (r + g - 2 * b) / 9
    hue = degrees(atan2(y, x)) % 360
    light = (achromatic(r, g, b) / AW) ** POWER
    t = eccentricity(hue) * hypot(x, y) / ((20 * r + 20 * g + 21 * b) / 20 + .305)
    f = xyz[1] / 100
    return hue, t ** .9 * CHROMA * sqrt(light), 116 * f ** (1 / 3) - 16 if f > .008856 else 903.2963 * f


def solve(hue, chroma, tone):
    """二分明度，直到亮度和色调相符。返回线性 RGB，可能超出屏幕范围。"""
    low, high, angle = .0001, 1, radians(hue)
    for _ in range(40):
        light = (low + high) / 2
        t = (chroma / sqrt(light) / CHROMA) ** (1 / .9)
        p = AW * light ** (1 / POWER) / NBB
        g = 23 * (p + .305) * t / (23 * eccentricity(hue) + 11 * t * cos(angle) + 108 * t * sin(angle))
        a, b = g * cos(angle), g * sin(angle)
        cone = [(460 * p + 451 * a + 288 * b) / 1403, (460 * p - 891 * a - 261 * b) / 1403,
                (460 * p - 220 * a - 6300 * b) / 1403]
        xyz = times(inverse(CONE), [copysign(100 / FL * max(0, 27.13 * abs(n) / (400 - abs(n))) ** (1 / .42), n) / d
                                    for n, d in zip(cone, SCALE)])
        low, high = (light, high) if xyz[1] < luminance(tone) else (low, light)
    return times(inverse(XYZ), xyz)


def color(hue, chroma, tone):
    """这个色相和色调下，彩度不超过 chroma 的颜色。屏幕显示不了就降彩度。"""
    if chroma < 1:  # 灰色直接按亮度算，CAM16 的零彩度带一点偏色
        best = [luminance(tone)] * 3
    else:
        best = solve(hue, chroma, tone)
    low, high = 0, chroma
    if not all(-.05 <= n <= 100.05 for n in best):
        for _ in range(24):
            middle = (low + high) / 2
            low, high = (middle, high) if all(-.05 <= n <= 100.05 for n in solve(hue, middle, tone)) else (low, middle)
        best = solve(hue, low, tone)
    return tuple(round(255 * (12.92 * n if n <= .0031308 else 1.055 * n ** (1 / 2.4) - .055))
                 for n in (min(1, max(0, n / 100)) for n in best))
