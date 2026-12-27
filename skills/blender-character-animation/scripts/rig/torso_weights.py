from kit.smooth import smooth


def torso_weights(points):
    """Trọng số thân theo độ cao: hông, bụng, ngực."""
    z = points[:, 2]
    belly, chest = smooth(z, 0.97, 1.09), smooth(z, 1.14, 1.30)
    return {"Hips": 1 - belly, "Spine": belly - chest, "Chest": chest}
