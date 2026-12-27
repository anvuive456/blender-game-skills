# Code phát animation (Bevy 0.20)

Rút gọn từ code đã chạy. Đổi tên cho hợp dự án.

```rust
/// Phải trùng thứ tự trong glTF (chữ cái).
const CLIPS: [&str; 3] = ["Attack", "Idle", "Run"];
/// Tốc độ (m/s) mà bước chạy gốc bám đất.
const RUN_GROUND_SPEED: f32 = 5.5;

#[derive(Component)]
struct ModelClips { graph: Handle<AnimationGraph>, nodes: Vec<AnimationNodeIndex> }

/// Gắn lên entity gameplay khi model đã nạp xong.
#[derive(Component)]
struct Animator { player: Entity, attack: AnimationNodeIndex, idle: AnimationNodeIndex, run: AnimationNodeIndex }

/// Thời điểm bắt đầu đòn, không sửa mỗi frame, để `is_changed` nghĩa là "đòn mới".
#[derive(Component)]
struct ActiveAttack { started: f32 }

fn spawn_model(commands: &mut Commands, hero: Entity, path: &'static str, assets: &AssetServer, graphs: &mut Assets<AnimationGraph>) {
    let clips = (0..CLIPS.len()).map(|i| assets.load(GltfAssetLabel::Animation(i).from_asset(path)));
    let (graph, nodes) = AnimationGraph::from_clips(clips);
    commands
        .spawn((
            WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(path))), // SceneRoot ở bản cũ
            ModelClips { graph: graphs.add(graph), nodes },
            ChildOf(hero),
        ))
        .observe(start_when_ready);
}

fn start_when_ready(
    ready: On<WorldInstanceReady>, // bevy::world_serialization
    mut commands: Commands,
    models: Query<(&ModelClips, &ChildOf)>,
    children: Query<&Children>,
    mut players: Query<&mut AnimationPlayer>,
) {
    let Ok((clips, hero)) = models.get(ready.entity) else { return };
    for entity in children.iter_descendants(ready.entity) {
        let Ok(mut player) = players.get_mut(entity) else { continue };
        let mut transitions = AnimationTransitions::new();
        transitions.play(&mut player, clips.nodes[1], Duration::ZERO).repeat();
        commands.entity(entity).insert((AnimationGraphHandle(clips.graph.clone()), transitions));
        commands.entity(hero.parent()).insert(Animator {
            player: entity, attack: clips.nodes[0], idle: clips.nodes[1], run: clips.nodes[2],
        });
        return;
    }
}

/// Chạy sau các system ra đòn và di chuyển.
fn animate(
    heroes: Query<(&Animator, &MoveSpeed, Has<MoveTarget>, Option<Ref<ActiveAttack>>)>,
    mut players: Query<(&mut AnimationPlayer, &mut AnimationTransitions)>,
) {
    for (animator, speed, moving, attack) in &heroes {
        let Ok((mut player, mut transitions)) = players.get_mut(animator.player) else { continue };
        let current = transitions.get_main_animation();
        if let Some(attack) = attack {
            // is_changed: đánh liên tiếp cùng động tác vẫn phát lại từ đầu.
            if attack.is_changed() || current != Some(animator.attack) {
                transitions.play(&mut player, animator.attack, Duration::from_millis(80));
            }
            continue;
        }
        let (node, playback) = if moving { (animator.run, speed.0 / RUN_GROUND_SPEED) } else { (animator.idle, 1.0) };
        if current != Some(node) {
            transitions.play(&mut player, node, Duration::from_millis(160)).set_speed(playback).repeat();
        }
    }
}
```

## Thứ tự system

Nhập liệu → ra đòn (kết thúc đòn cũ, rồi bắt đầu đòn mới) → di chuyển (bỏ qua entity đang ra đòn) → animation → camera, dùng một `SystemSet` nối `.chain()`. Kết thúc rồi bắt đầu trong cùng frame thì giữ chuột đánh liên tục không bị chớp về đứng.

## Test không cần cửa sổ

`AnimationPlayer` và `AnimationTransitions` tạo tay được, nên test logic chọn animation chỉ cần `App::new()` với một system: spawn player, spawn hero có `Animator`, thêm/bỏ `MoveTarget`, `ActiveAttack`, rồi so `get_main_animation()`. Với logic có thời gian, dùng `TimeUpdateStrategy::ManualDuration`; frame đầu tiên có delta bằng 0.
