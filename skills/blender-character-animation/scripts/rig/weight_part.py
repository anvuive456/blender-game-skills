import numpy as np


def weight_part(obj, weights):
    """Ghi vertex group cho một bộ phận từ {tên xương: trọng số từng đỉnh}; giữ tối đa bốn xương mỗi đỉnh, tổng bằng 1."""
    count = len(obj.data.vertices)
    bones = list(weights)
    table = np.clip(np.column_stack([np.broadcast_to(weights[b], count) for b in bones]), 0, 1)
    if len(bones) > 4:
        table[table < np.sort(table, axis=1)[:, -4:-3]] = 0
    table /= np.maximum(table.sum(axis=1, keepdims=True), 1e-9)
    for bone, column in zip(bones, table.T):
        group = obj.vertex_groups.new(name=bone)
        # Gom các đỉnh cùng trọng số để ghi nhanh.
        steps = np.round(column * 255).astype(int)
        for step in np.unique(steps[steps > 0]):
            group.add(np.flatnonzero(steps == step).tolist(), step / 255, "REPLACE")
