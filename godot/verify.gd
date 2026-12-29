extends "res://main.gd"


func _ready():
	super()
	call_deferred("photos" if "--photos" in OS.get_cmdline_user_args() else "verify")


func shutdown_test():
	set_physics_process(false)
	for a in find_children("*", "AudioStreamPlayer", true, false):
		a.stop()
		a.stream = null
	for a in rig.loop_audio.values():
		a.stop()
		a.stream = null
	var start = Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 550:
		await get_tree().process_frame
	get_tree().quit()


func snap(label):
	await get_tree().process_frame
	await get_tree().process_frame
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/g5-" + label + ".png")
	print(
		label,
		" ",
		local_feet(),
		" ",
		current,
		" ",
		s.warning(),
		" ",
		Engine.get_frames_per_second()
	)


func frames(count):
	for j in count:
		await get_tree().physics_frame


func drive_key(action, count):
	Input.action_press(action)
	await frames(count)
	Input.action_release(action)
	await frames(14)


func verify():
	await frames(6)
	await snap("start")
	pitch = -.32
	await drive_key("forward", 470)
	await snap("call")
	assert(current == 12)
	assert(rig.indicators.size() == 5)
	operate(12)
	await frames(150)
	operate(3)
	await frames(8)
	assert(s.lift > 0 and s.lift < 8.74 and lift_velocity == 0)
	operate(2)
	await frames(400)
	await snap("bottom")
	await drive_key("forward", 49)
	await snap("board")
	assert(abs(human.position.y - .194) < .01 and current == 11)
	operate(11)
	await frames(72)
	operate(1013)
	assert(not s.active(1013))
	await frames(325)
	await snap("top")
	assert(abs(human.position.y - 8.934) < .01 and s.locked)
	for rod in rig.links:
		var e = rod.get_meta("extras")
		if e.has("span"):
			assert(
				(
					rod.to_global(Vector3.FORWARD * e.span).distance_to(
						rig.parts[e.anchor].global_position
					)
					< .003
				)
			)
	operate(1013)
	await frames(145)
	operate(2)
	assert(lift_target == 0)
	await drive_key("forward", 56)
	await snap("lower")
	assert(local_feet().z < 2)
	for a in rig.areas:
		var id = a.get_meta("id")
		if id in range(968, 989):
			var q = ray(Vector3(.58, 10.64, -.32), a.global_position, 2)
			assert(q and q.collider == a and a.position.length() < 1)
	operate(1071)
	assert(not s.active(1071))
	operate(1013)
	await frames(136)
	for i in [967, 1091, 969, 970]:
		operate(i)
	await frames(125)
	operate(1094)
	await frames(123)
	operate(1071)
	await frames(550)
	for i in range(971, 989):
		operate(i)
	await frames(400)
	operate(1010)
	print("plant ", s.volts, " ", s.pressure, " ", s.flow, " ", s.active(1010))
	head = 1.57
	await drive_key("forward", 40)
	await snap("ladder")
	operate(3400)
	await frames(88)
	operate(3400)
	head = 0
	await drive_key("forward", 267)
	await snap("upper")
	assert(not climbing and abs(local_feet().y - 11.5) < .03)
	await drive_key("right", 39)
	await drive_key("forward", 51)
	await snap("seat")
	assert(current == 3401 and local_feet().y > 11.6)
	operate(3401)
	await frames(138)
	for i in [227, 119, 115, 339]:
		operate(i)
	await frames(189)
	operate(843)
	operate(1496)
	await frames(130)
	operate(1514)
	operate(1568)
	await frames(120)
	await snap("cold")
	assert(s.seated and s.warning() == "" and s.stance > .99)
	assert(not s.active(1208))
	shoot(1)
	assert(s.ammo[1] == 90)
	operate(1217)
	operate(1208)
	aim.y = -.055
	await frames(20)
	assert(hit.has("collider") and hit.collider.has_meta("hp"))
	Input.action_press("interact")
	Input.action_press("secondary")
	await frames(5)
	assert(s.ammo[1] == 90)
	Input.action_release("secondary")
	Input.action_release("interact")
	shoot(1)
	assert(s.ammo[1] == 89)
	operate(3511)
	operate(3410)
	await frames(188)
	assert(s.ammo[1] == 90 and s.stock[1] == 449)
	operate(3510)
	await snap("cockpit")
	view = 1
	await drive_key("forward", 155)
	await snap("external")
	print("travel ", rig.position)
	assert(rig.position.z < -3.8)
	Input.action_press("jump")
	await frames(145)
	assert(s.braced)
	shoot(0)
	assert(s.ammo[0] == 7)
	for i in [2, 3]:
		shoot(i)
	assert(s.ammo == [7, 90, 5, 5])
	Input.action_release("jump")
	operate(1568)
	await frames(140)
	operate(227)
	await drive_key("exit_seat", 43)
	await frames(135)
	await snap("out")
	assert(not s.seated and not capsule.disabled)
	await drive_key("forward", 51)
	await drive_key("right", 38)
	await snap("down")
	assert(near_ladder())
	operate(3400)
	await drive_key("back", 275)
	assert(not climbing and local_feet().y < 9.1)
	head = PI
	await drive_key("left", 39)
	operate(1013)
	await frames(140)
	await drive_key("forward", 68)
	await snap("return")
	assert(local_feet().z > 4.12 and local_feet().z < 4.61)
	operate(1013)
	await frames(132)
	operate(2)
	await frames(415)
	await snap("landed")
	assert(s.locked and abs(human.position.y - .194) < .02)
	await drive_key("forward", 40)
	assert(human.position.y < .04)
	quick()
	await frames(8)
	assert(s.seated and s.stable())
	operate(972)
	await frames(390)
	assert(s.pressure < 100 and not s.active(1514) and s.active(1568))
	operate(1048)
	assert(not s.active(1071))
	print("GAFTI-5 PASS")
	await shutdown_test()


func photos():
	await frames(12)
	await snap("start")
	s.lift = 8.74
	human.position = Vector3(0, .1, 6)
	pitch = -.31
	await snap("ground")
	s.lift = 0
	human.position = Vector3(0, 8.94, 4.18)
	pitch = -.21
	await snap("door")
	s.door = 1
	s.on[1013] = true
	await snap("inside")
	human.position = Vector3(.04, 8.97, .31)
	head = -1.07
	await snap("power")
	head = -.59
	pitch = -.42
	await snap("reactor")
	s.hatch = 1
	s.on[1096] = true
	human.position = Vector3(0, 11.52, .7)
	head = 0
	await snap("bridge")
	quick()
	await frames(24)
	await snap("cockpit")
	operate(3409)
	await snap("thermal")
	view = 1
	Input.action_press("forward")
	await frames(45)
	Input.action_release("forward")
	await snap("external")
	view = 2
	await snap("front")
	await shutdown_test()
