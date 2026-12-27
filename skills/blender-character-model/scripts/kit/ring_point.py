import numpy as np


def ring_point(theta, half_width, front, back, center_y, z, power=2.4):
    """Điểm trên tiết diện siêu elip; theta = 0 ở mặt trước (-Y), dương về phía +X."""
    s, c = np.sin(theta), np.cos(theta)
    depth = front if c > 0 else back
    k = 2 / power
    return np.array([half_width * np.sign(s) * abs(s) ** k, center_y - depth * np.sign(c) * abs(c) ** k, z])
