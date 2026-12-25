extends Node3D

# 仅供查看。取用组件时只需复制 aoshan 目录。
func _ready() -> void:
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.055, 0.095, 0.11)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.73, 0.78, 0.85)
    env.ambient_light_energy = 0.62
    $Camera.environment = env
    $Camera.position = Vector3(17, 20, -44)
    $Camera.look_at(Vector3(0, 13, 0), Vector3.UP)
    var index := 0
    for key in ["Lantern_A", "Lantern_B", "Lantern_C", "Lantern_Stand"]:
        var prop = load("res://aoshan/" + key + ".glb").instantiate()
        add_child(prop)
        prop.position = Vector3(-10 if index % 2 == 0 else -14, [21,21,13,9][index], 1)
        index += 1
    $Hoist.cycle_finished.connect(_replay)
    $Hoist.trigger()

func _replay() -> void:
    $Hoist.trigger.call_deferred()
