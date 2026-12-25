extends Node3D

## 发出的信号按数字模型的水效时序设置。粒子、音效与碰撞由调用方决定。
signal pour_started
signal water_arrived
signal cycle_finished

const CLIP: StringName = &"Hoist-and-tip_16s"
const POUR := 6.186
const ARRIVAL := 7.317
const LENGTH := 16.0
@export_range(0.05, 10, 0.05) var speed: float = 1.0
@onready var _player: AnimationPlayer = $Model/AnimationPlayer
var elapsed := 0.0
var running := false
var _revision := 0

func _ready() -> void:
    _player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    _player.play(CLIP)
    reset()

func _display(t: float) -> void:
    elapsed = clampf(t, 0.0, LENGTH)
    _player.seek(elapsed, true)

## 始终从头播放，运行时重复调用由调用方决定。
func trigger() -> void:
    _revision += 1
    _display(0.0)
    running = true
    set_process(true)

func reset() -> void:
    seek(0.0)

## 静默定位并暂停，便于美术检查指定帧。
func seek(seconds: float) -> void:
    _revision += 1
    running = false
    set_process(false)
    _display(seconds)

func resume() -> void:
    if elapsed < LENGTH:
        running = true
        set_process(true)

func _process(delta: float) -> void:
    step_seconds(delta * maxf(0.0, speed))

## 支持外部时钟。外部接管时先触发，再 set_process(false)。
func step_seconds(seconds: float) -> void:
    if not running or seconds <= 0.0:
        return
    var rev := _revision
    var previous := elapsed
    var target := minf(previous + seconds, LENGTH)
    if previous < POUR and target >= POUR:
        _display(POUR)
        pour_started.emit()
        if _revision != rev:
            return
    if previous < ARRIVAL and target >= ARRIVAL:
        _display(ARRIVAL)
        water_arrived.emit()
        if _revision != rev:
            return
    _display(target)
    if elapsed >= LENGTH:
        running = false
        set_process(false)
        cycle_finished.emit()
