"""Vẽ texture mẫu: python paint_textures.py <thư mục ra> [lọc theo tên...]. Cần numpy, pillow, scipy (không chạy trong Blender)."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from paint.paint_blade import paint_blade
from paint.paint_cloth import paint_cloth
from paint.paint_feather import paint_feather
from paint.paint_gold import paint_gold
from paint.paint_hair import paint_hair
from paint.paint_iron import paint_iron
from paint.paint_lamellar import paint_lamellar
from paint.paint_leather import paint_leather
from paint.paint_natural import paint_natural
from paint.paint_scale import paint_scale
from paint.paint_skin import paint_skin
from paint.paint_steel import paint_steel

JOBS = (paint_blade, paint_cloth, paint_feather, paint_gold, paint_hair, paint_iron, paint_lamellar, paint_leather, paint_natural, paint_scale, paint_skin, paint_steel)

if __name__ == "__main__":
    folder, only = Path(sys.argv[1]), sys.argv[2:]
    jobs = [job for job in JOBS if not only or any(word in job.__name__ for word in only)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for task in [pool.submit(job, folder) for job in jobs]:
            task.result()
