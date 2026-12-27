# blender-game-skills

Bộ skill giúp LLM (Claude Code và các agent đọc được `SKILL.md`) tự dựng nhân vật game bằng Blender: model, texture, xương, animation, xuất glTF và đưa vào Bevy. Mọi thứ chạy bằng script Python ở chế độ nền, không cần dịch vụ image-to-3D trả phí.

*Agent skills for building stylized game characters end to end with headless Blender Python (modeling, painted PBR textures, rigging, animation, glTF export, Bevy). Instructions are written in Vietnamese; scripts are plain Python and Rust.*

![Lính canh Đông Sơn: đứng, chạy, đâm giáo](docs/linh-canh.png)

Con lính trên do một agent dựng từ đầu, chỉ với bốn skill này và một câu yêu cầu: "làm 1 con lính canh thời Đông Sơn, cầm giáo dài, đội mũ lông chim, đóng khố có giáp ngực đồng, cần đứng chờ, chạy và đánh". Sau lần thử đó, các lỗi nó gặp đã được sửa vào skill.

## Các skill

| Skill | Việc |
| --- | --- |
| [`blender-character-model`](skills/blender-character-model/SKILL.md) | Dựng nhân vật, giáp, vũ khí; tỉ lệ người; vòng lặp render rồi sửa; bảng lỗi thường gặp |
| [`blender-game-textures`](skills/blender-game-textures/SKILL.md) | Vẽ texture màu, normal, ORM bằng numpy; bake bóng khe vào màu đỉnh |
| [`blender-character-animation`](skills/blender-character-animation/SKILL.md) | Bộ xương, trọng số, đứng chờ, chạy, sáu động tác đánh; váy và áo choàng |
| [`blender-to-bevy`](skills/blender-to-bevy/SKILL.md) | Xuất glTF, nối animation với gameplay, mipmap, chụp ảnh không cần cửa sổ |

Bốn skill gọi tên nhau và dùng chung quy ước, nên cài cả bộ.

## Cài đặt

Claude Code, dạng plugin:

```
/plugin marketplace add anvuive456/blender-game-skills
/plugin install blender-game-skills@blender-game-skills
```

Hoặc chép tay vào dự án (`.claude/skills/`) hay cho mọi dự án (`~/.claude/skills/`):

```sh
git clone https://github.com/anvuive456/blender-game-skills
mkdir -p ~/.claude/skills && cp -R blender-game-skills/skills/* ~/.claude/skills/
```

Sau đó cứ nói việc cần làm, ví dụ "dựng cho tôi một con yêu tinh cầm chuỳ, có chạy và đánh".

## Cần có

- Blender (đã chạy với 5.2 trên macOS). Bản khác hoặc hệ điều hành khác chưa thử.
- Python có `numpy`, `pillow`, `scipy` để vẽ texture.
- Lưới người CC0 của Blender Studio, tải tại [đây](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) (khoảng 50 MB, không kèm trong repo).
- Phần Bevy viết cho Bevy 0.20.

## Chạy thử không cần LLM

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P skills/blender-character-model/scripts/example_build.py -- human_base_meshes_bundle.blend out/
python3 skills/blender-to-bevy/scripts/check_gltf.py out/example.gltf --clips Attack,Idle,Run
```

Ra một nhân vật tối giản cầm giáo, có đủ xương và ba animation.

## Giới hạn

- Chỉ có sẵn bộ xương dáng người. Thú bốn chân, rồng, xe cộ phải tự viết thêm.
- Khuôn mặt và cơ bắp không bằng nghệ sĩ điêu khắc tay.
- Animation sinh bằng công thức, không phải mocap; không có cử động ngón tay và nét mặt.

## Giấy phép

[MIT](LICENSE). Lưới người của Blender Studio theo giấy phép CC0.
