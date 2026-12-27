from math import sin


def ripple(a, b, seed=0.0):
    """Nếp nhăn vải tất định: tổng vài sóng lệch pha, khoảng -1..1."""
    return (
        0.5 * sin(3.1 * a + 9.0 * b + seed)
        + 0.3 * sin(-5.3 * a + 17.0 * b + 1.7 * seed)
        + 0.2 * sin(8.7 * a + 31.0 * b + 2.9 * seed)
    )
