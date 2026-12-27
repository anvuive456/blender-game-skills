from kit.smooth import smooth


def cape_weights(points):
    """Trọng số áo choàng: ba đốt mỗi vạt, vạt trái và phải hoà nhau ở giữa lưng."""
    x, _, z = points.T
    first, second, third = 1 - smooth(z, 1.18, 1.44), 1 - smooth(z, 0.80, 1.10), 1 - smooth(z, 0.42, 0.72)
    left = smooth(x, -0.16, 0.16)
    weights = {"Chest": 1 - first}
    for letter, own in (("L", left), ("R", 1 - left)):
        weights[f"Cape1.{letter}"] = own * (first - second)
        weights[f"Cape2.{letter}"] = own * (second - third)
        weights[f"Cape3.{letter}"] = own * third
    return weights
