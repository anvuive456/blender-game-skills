from .noise import noise


def grunge(shape, seed):
    """Vết bẩn nhiều cỡ chồng lên nhau, giá trị 0..1."""
    return (
        0.45 * noise(shape, shape[1] / 14, seed)
        + 0.3 * noise(shape, shape[1] / 50, seed + 1)
        + 0.25 * noise(shape, 2, seed + 2)
    )
