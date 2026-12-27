from .surface_normal import surface_normal


def lifted(surface, distance):
    """Mặt mới cách mặt gốc một khoảng theo pháp tuyến; `distance` là số hoặc hàm (u, v).

    Pháp tuyến là du x dv: ra ngoài khi u tăng về +X ở mặt trước (theta của `ring_point`) và v tăng LÊN trên.
    v chạy xuống thì hướng bị đảo, lớp ngoài chìm vào thân: dùng khoảng cách âm.
    """

    def moved(u, v):
        d = distance(u, v) if callable(distance) else distance
        return surface(u, v) + surface_normal(surface, u, v) * d

    return moved
