extends SceneTree
var failure := false
var log_a: Array = []
var log_b: Array = []

func _initialize() -> void:
    call_deferred("_check")

func verify(condition: bool, note: String) -> void:
    if not condition:
        failure = true
        push_error(note)

func link_marks(obj, marks: Array) -> void:
    obj.pour_started.connect(func(): marks.append(["pour", obj.elapsed]))
    obj.water_arrived.connect(func(): marks.append(["arrive", obj.elapsed]))
    obj.cycle_finished.connect(func(): marks.append(["finish", obj.elapsed]))

func _check() -> void:
    var packed = load("res://aoshan/hoist.tscn")
    var a = packed.instantiate()
    var b = packed.instantiate()
    root.add_child(a)
    root.add_child(b)
    link_marks(a, log_a)
    link_marks(b, log_b)
    var player = a.get_node("Model/AnimationPlayer")
    var clip = player.get_animation(a.CLIP)
    var tracks := []
    for i in clip.get_track_count():
        tracks.append([str(clip.track_get_path(i)),clip.track_get_type(i)])
    print("IMPORT ", clip.length, " ", tracks)
    verify(is_equal_approx(clip.length, 16.0), "时长")
    var bucket_a = a.get_node("Model/Hoist/Bucket")
    var bucket_b = b.get_node("Model/Hoist/Bucket")
    var rest: Vector3 = bucket_b.position
    var rot: Quaternion = bucket_b.quaternion
    a.trigger()
    a.step_seconds(6.17)
    verify(log_a.is_empty(), "未到出水时刻")
    verify(bucket_a.position.y > rest.y + 10, "提桶位移不足")
    a.step_seconds(0.58)
    verify(log_a == [["pour", 6.186]], "桶沿时刻")
    verify(bucket_a.quaternion.angle_to(rot) > 0.4, "翻桶未转动")
    verify(bucket_b.position.is_equal_approx(rest) and log_b.is_empty(), "两实例互相影响")
    a.step_seconds(1)
    verify(log_a.size() == 2, "入柜时刻")
    a.step_seconds(30)
    a.step_seconds(1)
    var expected := [["pour",6.186],["arrive",7.317],["finish",16.0]]
    verify(log_a == expected and not a.running, "周期结束")
    b.trigger()
    b.step_seconds(25)
    verify(log_b == expected, "跨帧时刻丢失")
    print("CUES ", log_a, " ", log_b)
    a.seek(6.55)
    verify(not a.running and log_a == expected and a.elapsed == 6.55,"静默定位")
    a.resume()
    a.step_seconds(1.1)
    verify(log_a.size() == 4 and log_a[3][0] == "arrive","断点恢复")
    a.reset()
    verify(bucket_a.position.is_equal_approx(rest) and not a.running,"复位")
    b.pour_started.connect(b.reset, CONNECT_ONE_SHOT)
    b.trigger()
    b.step_seconds(16.0)
    verify(not b.running and b.elapsed == 0 and log_b.size() == 4,"回调复位")
    a.free()
    b.free()
    for filename in ["Lantern_A","Lantern_B","Lantern_C","Lantern_Stand"]:
        var prop = load("res://aoshan/" + filename + ".glb").instantiate()
        root.add_child(prop)
        var node = prop.find_children("*","MeshInstance3D",true,false)[0]
        var box: AABB = node.global_transform * node.get_aabb()
        var axis: float = box.position.y if filename == "Lantern_Stand" else box.end.y
        verify(absf(axis) < 0.0001 and node.mesh.get_surface_count()==2,filename+" 轴心或材质")
        print("PIVOT ", filename, " ", axis, " surfaces=", node.mesh.get_surface_count())
        prop.free()
    var display = load("res://inspect.tscn").instantiate()
    root.add_child(display)
    verify(display.get_node("Hoist").running and display.get_node("Camera").current, "陈列场景")
    display.free()
    print("RESULT ", "FAIL" if failure else "PASS")
    quit(1 if failure else 0)
