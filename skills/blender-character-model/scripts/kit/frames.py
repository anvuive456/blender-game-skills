import numpy as np


def frames(points, hint=(0, -1, 0)):
    """Hệ trục (tiếp tuyến, pháp tuyến, trục phụ) trượt không xoắn dọc theo đường."""
    points = np.array(points, float)
    tangent = np.gradient(points, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True) + 1e-12
    normal = np.array(hint, float)
    normals = []
    for t in tangent:
        normal = normal - t * np.dot(normal, t)
        normal /= np.linalg.norm(normal) + 1e-12
        normals.append(normal)
    normals = np.array(normals)
    return tangent, normals, np.cross(tangent, normals)
