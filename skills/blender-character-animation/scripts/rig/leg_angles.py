from math import acos, atan2, cos, degrees, hypot, sin

THIGH, SHIN = 0.432, 0.395


def leg_angles(hip_height, ahead, ankle_height):
    """Góc đùi và cẳng chân so với phương thẳng đứng (độ, dương là về trước) khi cổ chân ở vị trí cho trước."""
    down = hip_height - ankle_height
    reach = min(hypot(ahead, down), THIGH + SHIN - 1e-4)
    bend = acos((THIGH**2 + reach**2 - SHIN**2) / (2 * THIGH * reach))
    thigh = atan2(ahead, down) + bend
    shin = atan2(ahead - THIGH * sin(thigh), down - THIGH * cos(thigh))
    return degrees(thigh), degrees(shin)
