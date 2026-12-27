from .add_mesh import add_mesh


def grid(name, points, uvs, material, closed=False, sharp=40, inside=False):
    """Lưới ô vuông từ bảng điểm points[i][j]; `closed` nối hàng cuối về hàng đầu."""
    rows, columns = len(points), len(points[0])
    flat = [p for row in points for p in row]
    faces, corners = [], []
    for i in range(rows if closed else rows - 1):
        for j in range(columns - 1):
            loop = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            faces.append([(a % rows) * columns + b for a, b in loop])
            corners += [uvs(a, b) for a, b in loop]
    return add_mesh(name, flat, faces, corners, material, sharp, inside)
