import numpy as np

from kit.smooth import smooth


def head_weights(points, lift):
    """Trọng số phần đầu: ngực, cổ rồi sọ. `lift` là độ nâng đầu so với lưới gốc."""
    z = points[:, 2] - lift
    # Cằm thấp ngang đáy sọ: tính như cao hơn theo độ nhô ra trước, để cả hàm đi theo xương Head.
    z = z + 1.1 * np.clip(-points[:, 1] - 0.03, 0, None) * (z > 1.42)
    neck, skull = smooth(z, 1.39, 1.45), smooth(z, 1.46, 1.53)
    return {"Chest": 1 - neck, "Neck": neck - skull, "Head": skull}
