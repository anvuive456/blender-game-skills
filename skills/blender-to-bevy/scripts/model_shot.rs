//! Chụp một model glTF trong Bevy mà không mở cửa sổ. Chép vào `examples/model_shot.rs`, chạy xong thì xoá.
//!   MODEL=models/a.gltf ANIM=4 OUT=/tmp/a.png cargo run --example model_shot
//! MODEL tính từ `assets/`; ANIM là số thứ tự animation (bỏ trống thì đứng ở tư thế gốc).
//! Ảnh có ba ô: chính diện gần, sau lưng gần, và góc camera MOBA từ xa.
use std::{env, time::Duration};

use bevy::{
    app::ScheduleRunnerPlugin,
    asset::RenderAssetUsages,
    camera::{RenderTarget, Viewport},
    gltf::GltfAssetLabel,
    prelude::*,
    render::{
        render_resource::TextureFormat,
        view::screenshot::{Screenshot, save_to_disk},
    },
    window::ExitCondition,
    winit::WinitPlugin,
    world_serialization::WorldInstanceReady,
};

#[derive(Resource)]
struct Shot {
    image: Handle<Image>,
    ready_at: Option<f32>,
    taken: bool,
}

#[derive(Component)]
struct Clip(Handle<AnimationGraph>, AnimationNodeIndex);

fn main() {
    App::new()
        .add_plugins((
            DefaultPlugins
                .set(WindowPlugin {
                    primary_window: None,
                    exit_condition: ExitCondition::DontExit,
                    ..default()
                })
                .disable::<WinitPlugin>(),
            ScheduleRunnerPlugin::run_loop(Duration::from_millis(16)),
        ))
        .add_systems(Startup, setup)
        .add_systems(Update, shoot)
        .run();
}

fn setup(
    mut commands: Commands,
    assets: Res<AssetServer>,
    mut images: ResMut<Assets<Image>>,
    mut graphs: ResMut<Assets<AnimationGraph>>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let mut target = Image::new_target_texture(1500, 500, TextureFormat::Rgba8UnormSrgb, None);
    target.asset_usage = RenderAssetUsages::all();
    let image = images.add(target);
    commands.insert_resource(Shot {
        image: image.clone(),
        ready_at: None,
        taken: false,
    });
    for (index, eye) in [
        Vec3::new(-1.4, 1.5, 3.6),
        Vec3::new(1.4, 1.7, -3.6),
        Vec3::new(0.0, 11.0, 8.0),
    ]
    .into_iter()
    .enumerate()
    {
        commands.spawn((
            Camera3d::default(),
            Camera {
                order: index as isize,
                viewport: Some(Viewport {
                    physical_position: UVec2::new(index as u32 * 500, 0),
                    physical_size: UVec2::splat(500),
                    ..default()
                }),
                clear_color: if index == 0 {
                    ClearColorConfig::Default
                } else {
                    ClearColorConfig::None
                },
                ..default()
            },
            RenderTarget::Image(image.clone().into()),
            Transform::from_translation(eye).looking_at(Vec3::Y, Vec3::Y),
        ));
    }
    commands.spawn((
        DirectionalLight {
            illuminance: 9_000.0,
            shadow_maps_enabled: true,
            ..default()
        },
        Transform::from_xyz(-3.0, 5.0, 4.0).looking_at(Vec3::ZERO, Vec3::Y),
    ));
    // Đèn phụ để ô sau lưng không tối đen.
    commands.spawn((
        DirectionalLight {
            illuminance: 4_000.0,
            ..default()
        },
        Transform::from_xyz(3.0, 4.0, -5.0).looking_at(Vec3::ZERO, Vec3::Y),
    ));
    commands.spawn((
        Mesh3d(meshes.add(Plane3d::default().mesh().size(20.0, 20.0))),
        MeshMaterial3d(materials.add(Color::srgb(0.45, 0.42, 0.36))),
    ));

    let model = env::var("MODEL").expect("đặt MODEL=đường/dẫn.gltf");
    let mut entity = commands.spawn(WorldAssetRoot(
        assets.load(GltfAssetLabel::Scene(0).from_asset(model.clone())),
    ));
    if let Ok(index) = env::var("ANIM") {
        let clip = assets.load(GltfAssetLabel::Animation(index.parse().unwrap()).from_asset(model));
        let (graph, node) = AnimationGraph::from_clip(clip);
        entity.insert(Clip(graphs.add(graph), node));
    }
    entity.observe(start);
}

fn start(
    ready: On<WorldInstanceReady>,
    mut commands: Commands,
    clips: Query<&Clip>,
    children: Query<&Children>,
    mut players: Query<&mut AnimationPlayer>,
    mut shot: ResMut<Shot>,
    time: Res<Time>,
) {
    shot.ready_at = Some(time.elapsed_secs());
    let Ok(clip) = clips.get(ready.entity) else {
        return;
    };
    for child in children.iter_descendants(ready.entity) {
        if let Ok(mut player) = players.get_mut(child) {
            player.play(clip.1).repeat();
            commands
                .entity(child)
                .insert(AnimationGraphHandle(clip.0.clone()));
        }
    }
}

fn shoot(
    mut commands: Commands,
    mut shot: ResMut<Shot>,
    time: Res<Time>,
    mut exit: MessageWriter<AppExit>,
) {
    let now = time.elapsed_secs();
    if now > 40.0 {
        error!("model không nạp được sau 40 giây");
        exit.write(AppExit::error());
    }
    let Some(ready) = shot.ready_at else {
        return;
    };
    // Shader biên dịch bất đồng bộ nên chờ vài giây mới chụp.
    if !shot.taken && now > ready + 4.0 {
        shot.taken = true;
        let output = env::var("OUT").unwrap_or("model_shot.png".into());
        commands
            .spawn(Screenshot::image(shot.image.clone()))
            .observe(save_to_disk(output));
    }
    if now > ready + 5.5 {
        exit.write(AppExit::Success);
    }
}
