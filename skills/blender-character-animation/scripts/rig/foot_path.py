from kit.smooth_table import smooth_table

# Pha 0 là lúc gót chạm đất; tới 0.25 bàn chân trượt đều về sau (chân trụ), rồi vung lên phía trước.
# Cột: pha, vị trí về phía trước (m), độ cao cổ chân (m), độ gập mũi chân xuống (độ).
KEYS = [
    (0.00, 0.34, 0.00, -10), (0.06, 0.14, 0.00, 0), (0.125, -0.08, 0.00, 2), (0.19, -0.29, 0.02, 16), (0.25, -0.48, 0.09, 42),
    (0.38, -0.56, 0.34, 78), (0.52, -0.24, 0.38, 62), (0.66, 0.14, 0.26, 24), (0.80, 0.40, 0.14, -4), (0.92, 0.42, 0.045, -14),
]


def foot_path(phase):
    """Vị trí cổ chân khi chạy tại `phase` (lặp theo 1): (về trước, lên cao, gập mũi chân)."""
    phase %= 1.0
    around = [(p - 1, *rest) for p, *rest in KEYS[-3:]] + KEYS + [(p + 1, *rest) for p, *rest in KEYS[:3]]
    return tuple(float(v) for v in smooth_table(around, phase))
