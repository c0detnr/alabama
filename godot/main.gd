extends Node3D
var s = preload("res://plant.gd").new()
var rig = preload("res://rig.gd").new()
var field = preload("res://world.gd").new()
var human = CharacterBody3D.new()
var capsule = CollisionShape3D.new()
var eye = Camera3D.new()
var torch = SpotLight3D.new()
var hud = CanvasLayer.new()
var hint = Label.new()
var status = Label.new()
var list = Label.new()
var dot = Label.new()
var feed = SubViewport.new()
var sensor = Camera3D.new()
var screens = []
var materials = []
var current = -1
var lift_target = 0.
var lift_velocity = 0.
var climbing = false
var climb = 0.
var align_time = 0.
var transition = 0.
var leaving = false
var exit_time = 0.
var entry = Vector3.ZERO
var entry_angle = 0.
var pitch = .25
var head = 0.
var aim = Vector2.ZERO
var lean = 0.
var bob = 0.
var view = 0
var inspection = 0.
var manual = false
var alert_time = 0.
var paused = false
var crouched = false
var hold = -1
var mouse_locked = false
var stick = Vector2.ZERO
var drag = 0.
var mist = CPUParticles3D.new()
var screen_clock = 0.
var hit = {}
var last_step = 0.
var origin = Vector3(0, .02, 25)
const EYE = Vector3(0, 12.713, -2.415)
const BINDINGS = {
	"forward": KEY_W,
	"back": KEY_S,
	"left": KEY_A,
	"right": KEY_D,
	"fast": KEY_SHIFT,
	"low": KEY_CTRL,
	"jump": KEY_SPACE,
	"use": KEY_E,
	"light": KEY_F,
	"pause_sim": KEY_ESCAPE,
	"interact": KEY_ALT,
	"side_l": KEY_Q,
	"side_r": KEY_E,
	"brake": KEY_B,
	"permit": KEY_X,
	"center": KEY_Z,
	"reload": KEY_R,
	"safety": KEY_G,
	"camera_next": KEY_C,
	"view_next": KEY_V,
	"night": KEY_N,
	"thermal": KEY_T,
	"beam": KEY_H,
	"cabin": KEY_L,
	"wiper": KEY_P,
	"exit_seat": KEY_Y,
	"help_sim": KEY_F1,
	"quick": KEY_F5,
	"park": KEY_F6,
	"slot1": KEY_1,
	"slot2": KEY_2,
	"slot3": KEY_3,
	"slot4": KEY_4,
	"harness": KEY_K,
	"power": KEY_I,
	"boot": KEY_O,
	"optic": KEY_U,
	"calibrate": KEY_J,
	"lean": KEY_UP
}
const KEYS = {
	"brake": 1568,
	"permit": 1514,
	"reload": 3410,
	"safety": 1208,
	"camera_next": 3407,
	"night": 3408,
	"thermal": 3409,
	"beam": 3411,
	"cabin": 983,
	"wiper": 1682,
	"harness": 227,
	"power": 115,
	"boot": 339,
	"optic": 843,
	"calibrate": 1496
}
const MFD = [
	[590, 594, 598, 602, 606, 609, 612, 615, 618, 621, 624, 627, 630],
	[339, 343, 347, 351, 355, 358, 361, 364, 367, 370, 373, 376, 379],
	[764, 768, 772, 776, 780, 783, 786, 789, 792, 795, 798, 801, 804]
]
const OSB = [
	[3500, 3501, 972, 973, 1568, 974, 975, 976, 977, 978, 986, 983, 988],
	[339, 3407, 3408, 3409, 3406, 843, 3411, 1682, 3405, 3420, 3421, 3406, 3407],
	[3510, 3511, 3512, 3513, 3410, 1409, 1404, 1395, 1418, 1208, 3406, 3410, 3405]
]


func _ready():
	process_mode = Node.PROCESS_MODE_ALWAYS
	for action in BINDINGS:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		var e = InputEventKey.new()
		e.physical_keycode = BINDINGS[action]
		InputMap.action_add_event(action, e)
	for action in ["primary", "secondary", "designate", "wheel_up", "wheel_down"]:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		var e = InputEventMouseButton.new()
		e.button_index = ["", "primary", "secondary", "designate", "wheel_up", "wheel_down"].find(
			action
		)
		InputMap.action_add_event(action, e)
	add_child(field)
	add_child(rig)
	rig.setup(s)
	add_child(human)
	human.position = origin
	human.floor_snap_length = .26
	human.safe_margin = .002
	human.add_child(capsule)
	capsule.shape = CapsuleShape3D.new()
	capsule.shape.radius = .236
	capsule.shape.height = 1.8
	capsule.position.y = .9
	add_child(eye)
	eye.current = true
	eye.near = .018
	eye.far = 2600
	eye.add_child(torch)
	torch.light_energy = 6
	torch.spot_angle = 26
	torch.spot_range = 21
	torch.visible = false
	add_child(hud)
	for l in [hint, status, list, dot]:
		hud.add_child(l)
		l.add_theme_font_size_override("font_size", 16)
		l.add_theme_constant_override("outline_size", 5)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .86))
		l.modulate = Color("ffdfa7")
	for l in [hint, status, dot]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.size = Vector2(820, 30)
		l.position.x = 230
	hint.position.y = 393
	status.position.y = 625
	dot.position.y = 344
	dot.text = "·"
	dot.add_theme_font_size_override("font_size", 24)
	list.position = Vector2(26, 23)
	list.add_theme_font_size_override("font_size", 15)
	rig.frame.add_child(mist)
	mist.position = Vector3(0, 9, -10)
	mist.emitting = false
	mist.amount = 128
	mist.lifetime = 5
	mist.direction = Vector3.UP
	mist.spread = 80
	mist.initial_velocity_min = 1.
	mist.initial_velocity_max = 4.
	mist.gravity = Vector3(0, .4, 0)
	mist.scale_amount_min = 1.8
	mist.scale_amount_max = 4.
	var fog_mesh = SphereMesh.new()
	fog_mesh.radial_segments = 10
	fog_mesh.rings = 5
	mist.mesh = fog_mesh
	var fog_material = StandardMaterial3D.new()
	fog_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fog_material.albedo_color = Color(.37, .39, .4, .14)
	mist.material_override = fog_material
	setup_displays()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	notice("F1   •   Çalıştırma listesi       E   •   Etkileşim       F5   •   Hızlı başlat", 8)


func setup_displays():
	feed.size = Vector2i(640, 256)
	add_child(feed)
	feed.add_child(sensor)
	sensor.current = true
	sensor.far = 2500
	sensor.near = .15
	sensor.cull_mask = 1
	for i in [1049, 1050, 1051, 1052, 32, 33, 41, 42, 43, 44, 45, 46, 47, 50]:
		rig.n[i].hide()
	for page in 6:
		var vp = SubViewport.new()
		vp.disable_3d = true
		vp.size = [
			Vector2i(400, 280),
			Vector2i(700, 280),
			Vector2i(400, 280),
			Vector2i(360, 212),
			Vector2i(620, 306),
			Vector2i(328, 96)
		][page]
		add_child(vp)
		var panel = preload("res://screen.gd").new()
		panel.s = s
		panel.page = page
		panel.feed = feed.get_texture()
		panel.width = vp.size.x
		panel.h = vp.size.y
		vp.add_child(panel)
		screens.append(panel)
		var m = MeshInstance3D.new()
		var parent = rig.n[[586, 335, 760, 1061, 53, 36][page]]
		parent.add_child(m)
		m.layers = 2
		m.mesh = QuadMesh.new()
		m.mesh.size = [
			Vector2(.389, .269),
			Vector2(.69, .269),
			Vector2(.389, .269),
			Vector2(.361, .212),
			Vector2(1.23, .61),
			Vector2(.38, .136)
		][page]
		m.position = [
			Vector3(0, 0, -.001),
			Vector3(0, 0, -.001),
			Vector3(0, 0, -.001),
			Vector3(-1.019, 10.019, -.404),
			Vector3(0, .128, 0),
			Vector3(-.205, .16, -.134)
		][page]
		if page < 4:
			m.rotation.y = PI
		else:
			m.rotation.x = -PI / 2
		if page < 3:
			parent.visible = true
		var mat = StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_texture = vp.get_texture()
		m.material_override = mat
		materials.append(mat)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func update_displays(dt):
	screen_clock -= dt
	if screen_clock > 0:
		return
	screen_clock = .055 if s.seated else .17
	feed.render_target_update_mode = (
		SubViewport.UPDATE_ALWAYS if s.optics() and view == 0 else SubViewport.UPDATE_DISABLED
	)
	for i in screens.size():
		var panel = screens[i]
		panel.queue_redraw()
		panel.get_parent().render_target_update_mode = SubViewport.UPDATE_ONCE
		var b = .24 + s.values[384] * .48 + s.values[1613] * .32 + s.values[332] * .26
		if i == 0:
			b *= .5 + s.values.get(574, .5)
		if i == 2:
			b *= .5 + s.values.get(545, .5)
		if i == 4:
			b *= .4 + s.values[116]
		materials[i].albedo_color = Color(b, b, b)


func down(action):
	return Input.is_action_pressed(action)


func just(action):
	return Input.is_action_just_pressed(action)


func notice(msg, duration = 2.4):
	status.text = msg
	alert_time = duration


func sound(id, volume = -9., rate = 1.):
	var a = AudioStreamPlayer.new()
	add_child(a)
	a.stream = load("res://audio/" + id + ".wav")
	a.volume_db = volume
	a.pitch_scale = rate
	a.finished.connect(a.queue_free)
	a.play()


func _input(e):
	if e.is_action_pressed("pause_sim"):
		paused = not paused
		get_tree().paused = paused
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if paused else Input.MOUSE_MODE_CAPTURED
		status.text = "DURAKLATILDI   /   Esc" if paused else ""
		hold = -1
		rig.pressed = -1
		return
	if e.is_action_released("primary") or e.is_action_released("secondary"):
		if not down("primary") and not down("secondary"):
			mouse_locked = false
	if (
		(e.is_action_pressed("primary") or e.is_action_pressed("secondary"))
		and (not s.seated or down("interact") or transition > 0)
	):
		mouse_locked = true
	if paused or transition > 0:
		return
	if e.is_action_pressed("park"):
		get_tree().reload_current_scene()
		return
	if e.is_action_pressed("quick"):
		quick()
		return
	if e.is_action_pressed("help_sim"):
		manual = not manual
	if e is InputEventMouseMotion:
		if hold in [1304, 1673]:
			stick = (stick + e.relative * .012).limit_length()
			if hold == 1304:
				aim.x = clamp(aim.x - e.relative.x * .003, -1.38, 1.38)
				aim.y = clamp(aim.y - e.relative.y * .003, -.53, .48)
			return
		if (
			hold >= 0
			and rig.controls.has(hold)
			and rig.controls[hold].control_type in ["lever", "rotary", "valve", "joystick"]
		):
			drag -= e.relative.y * .009
			if abs(drag) > .075:
				adjust(hold, drag)
				drag = 0
			return
		var delta = e.relative * .0022 * eye.fov / 73
		if s.seated and not down("light") and not down("interact"):
			aim.x = clamp(aim.x - delta.x, -1.38, 1.38)
			aim.y = clamp(aim.y - delta.y, -.53, .48)
		else:
			head -= delta.x
			if s.seated:
				head = clamp(head, -2.35, 2.35)
			pitch = clamp(pitch - delta.y, -1.54, 1.49)
	if (
		e.is_action_released("primary")
		or e.is_action_released("use")
		or e.is_action_released("interact")
	):
		hold = -1
		rig.pressed = -1
	if e.is_action_pressed("wheel_up") or e.is_action_pressed("wheel_down"):
		var amount = 1 if e.is_action_pressed("wheel_up") else -1
		if (
			current >= 0
			and rig.controls.has(current)
			and rig.controls[current].control_type in ["vent", "rotary", "valve", "slide"]
		):
			adjust(current, amount * .1)
		elif s.seated and not down("interact"):
			s.zoom = clamp(s.zoom + amount * .5, 1., 8.)
		else:
			inspection = clamp(inspection + amount * 5, 0, 39)
	if not s.seated:
		if e.is_action_pressed("light"):
			torch.visible = not torch.visible
		if e.is_action_pressed("jump") and near_ladder():
			operate(3400)
		elif e.is_action_pressed("use") or e.is_action_pressed("primary"):
			interact()
		return
	if e.is_action_pressed("view_next"):
		view = (view + 1) % 3
	if e.is_action_pressed("center"):
		aim = Vector2.ZERO
	if down("interact"):
		if e.is_action_pressed("primary") and view == 0:
			interact()
		return
	if e.is_action_pressed("designate"):
		operate(3406)
	for action in KEYS:
		if e.is_action_pressed(action):
			if action == "safety":
				s.on[1217] = true
			if action == "power":
				s.on[119] = true
			operate(KEYS[action])
	for j in 4:
		if e.is_action_pressed("slot" + str(j + 1)):
			operate(3510 + j)


func quick():
	s.quick()
	hold = -1
	rig.pressed = -1
	climbing = false
	transition = 0
	leaving = false
	entry = Vector3(0, 11.66, -1.28)
	head = 0
	pitch = -.31
	aim = Vector2.ZERO
	lift_target = 0
	lift_velocity = 0
	s.on[3] = false
	s.hatch = 1
	s.on[1096] = true
	capsule.disabled = true
	torch.visible = false
	view = 0
	notice("SİSTEMLER HAZIR    /    SPACE  Denge    •    V  Dış görünüş")


func interact():
	if current < 0:
		return
	stick = Vector2.ZERO
	hold = current
	rig.pressed = current
	drag = 0
	operate(current)


func action_id(i):
	for j in 3:
		var index = MFD[j].find(i)
		if index >= 0:
			return OSB[j][index]
	return s.key(i)


func title(i):
	var k = action_id(i)
	if k in range(3510, 3514):
		return s.WEAPONS[k - 3510]
	var text = s.name_for(k)
	if i in [229, 3413]:
		return "Koltuk yüksekliği"
	if k in [3500, 3501, 3420, 3421]:
		text = {3500: "Sistem", 3501: "Elektrik", 3420: "Yaklaştır", 3421: "Uzaklaştır"}[k]
	if not text and rig.controls.has(i):
		text = rig.controls[i].interaction_id.replace("pilot/", "").replace("M5 ", "").replace(
			"B5 ", ""
		)
	if k in [1044, 1045, 114, 118, 116, 384, 332, 1573, 1588, 1613, 25, 26]:
		text += "   %d %%" % (s.values[k] * 100)
	elif (
		k
		in [
			968,
			971,
			972,
			973,
			974,
			975,
			976,
			977,
			978,
			979,
			980,
			981,
			982,
			983,
			984,
			985,
			986,
			987,
			988,
			969,
			970,
			967,
			227,
			1514,
			1568,
			115,
			843,
			1208,
			1010
		]
	):
		text += "   •   " + ("DEVREDE" if s.active(k) else "KAPALI")
	return text


func adjust(i, amount):
	var k = action_id(i)
	if k == 1304 or k == 1673:
		return
	if k == 1373:
		s.selected = posmod(s.selected + int(sign(amount)), 4)
	elif k in [1356, 21, 22]:
		if k in [21, 22]:
			s.radio_band = k - 21
		s.channel = posmod(s.radio_channels[s.radio_band] - 1 + int(sign(amount)), 16) + 1
		s.radio_channels[s.radio_band] = s.channel
		s.values[k] = (s.channel - 1) / 15.
		notice("KANAL %02d" % s.channel)
	elif k == 3420:
		s.zoom = clamp(s.zoom + sign(amount) * .5, 1, 8)
	elif rig.controls[i].control_type == "lever":
		if s.active(k) != (amount > 0):
			operate(i)
	else:
		s.values[k] = clamp(s.values.get(k, .5) + amount, 0, 1)
		notice(
			(
				"%s    %d %%"
				% [s.name_for(k) if s.name_for(k) else rig.controls[i].original, s.values[k] * 100]
			)
		)


func operate(i):
	var k = action_id(i)
	if i in [91, 92]:
		s.on[i] = not s.active(i)
		rig.n[1722].visible = not (s.active(91) and s.active(92))
		notice("CAM AYRILDI" if not rig.n[1722].visible else "CAM MANDALI")
		return
	if i in [3413, 229]:
		s.values[3413] = fposmod(s.values[3413] + .25, 1.25)
		s.on[229] = s.values[3413] > .5
		return
	rig.pulse[i] = s.clock + .18
	sound("click", -15)
	if i in [115, 117] and not s.active(119 if i == 115 else 120):
		return notice("ÖNCE KORUMAYI KALDIR")
	if i in [1303, 1672]:
		return shoot(s.selected if i == 1303 else 1)
	if i in [1119, 1142, 1304, 1673]:
		return
	if rig.controls.has(i) and rig.controls[i].control_type in ["rotary", "valve", "vent"]:
		adjust(i, -1 if s.values.get(k, .5) >= .99 else .1)
		return
	match k:
		12, 2, 11:
			if s.door > 0 or s.active(1013):
				return notice("ARKA KAPI AÇIK")
			if s.seated or s.stance > .001:
				return notice("ÖNCE PARK ET")
			if k != 11 and local_feet().y > 8.5 and local_feet().z < 3.34:
				return notice("ÖNCE PLATFORMUN ORTASINA GEÇ")
			lift_target = 0. if k == 11 else 8.74
			s.on[3] = false
			s.locked = false
		3:
			s.on[3] = true
			lift_velocity = 0.
			notice("ASANSÖR DURDU")
		1013, 1016, 1017:
			if not s.locked or s.lift > .001:
				return notice("ASANSÖR KİLİTLENMEDİ")
			if obstructed() and (s.active(1013) or abs(local_feet().x) > .45):
				return notice("KAPI EŞİĞİNİ BOŞALT")
			s.on[1013] = not s.active(1013)
			s.on[1017] = k == 1017 and s.active(1013)
			sound("door")
		1096:
			if climbing or near_opening():
				return notice("KAPAK ALANINI BOŞALT")
			s.on[1096] = not s.active(1096)
			sound("door", -14, 1.3)
		3400:
			if not near_ladder():
				return notice("MERDİVENE YAKLAŞ")
			if s.hatch < .99:
				s.on[1096] = true
				return notice("KAPAK AÇILIYOR   /   SPACE")
			if not climbing:
				climbing = true
				align_time = .55
				climb = 1. if local_feet().y > 11 else 0.
				entry = local_feet()
				capsule.disabled = true
		3401:
			if local_feet().y < 11.3 or local_feet().z > -.48:
				return notice("KOLTUĞA YAKLAŞ")
			entry = local_feet()
			entry_angle = head - rig.frame.global_rotation.y
			transition = 2.1
			leaving = false
			capsule.disabled = true
			torch.visible = false
		3403:
			manual = not manual
		3404:
			s.on[3404] = true
			torch.visible = true
			torch.spot_range = 48
			notice("BAKIM FENERİ   /   F")
		3405:
			aim = Vector2.ZERO
		3406:
			if not s.optics():
				return notice("OPTİK DEVRE DIŞI")
			s.tracking = not s.tracking and not hit.is_empty()
			if s.tracking:
				s.target = hit.position
			notice("HEDEF %d m" % s.range_m if s.tracking else "TAKİP KAPALI")
		3412, 1702:
			if not s.aux() or not s.active(982):
				return notice("TELSİZ KAPALI")
			if s.radio_volume < s.values.get(23 + s.radio_band, 0.) * .5:
				return notice("SUSTURMA EŞİĞİ")
			sound("radio", -35 + s.radio_volume * 29, 1.25 + s.channel * .045)
			notice("CH %02d   /   TEST OK" % s.channel)
		3416:
			s.on[979] = not s.active(979)
		3500, 3501:
			s.pages[0] = k - 3500
		3510, 3511, 3512, 3513:
			s.selected = k - 3510
		3420, 3421:
			s.zoom = clamp(s.zoom + (1 if k == 3420 else -1), 1., 8.)
		_:
			var msg = s.operate(k)
			if msg:
				notice(msg)
			else:
				notice(title(i), 1.2)


func local_feet():
	return rig.frame.to_local(human.position)


func near_ladder():
	var p = local_feet()
	return p.y > 8.7 and Vector2(p.x + 1.61, p.z - 1.66).length() < 1.23


func near_opening():
	var p = local_feet()
	return p.y > 11 and p.x < -1.1 and p.z > 1.05


func obstructed():
	var p = local_feet()
	return not s.seated and abs(p.x) < 1.04 and p.y > 8.32 and p.z > 2.57 and p.z < 4.1


func boarding(dt):
	var p = local_feet()
	var riding = abs(p.x) < 1.07 and p.z > 2.94 and p.z < 4.77 and abs(p.y - (8.933 - s.lift)) < .11
	var below = (
		abs(p.x) < 1.31
		and p.z > 2.78
		and p.z < 4.91
		and p.y < 8.73 - s.lift
		and p.y + capsule.shape.height > 8.46 - s.lift
	)
	if below and lift_target > s.lift and not s.seated:
		s.on[3] = true
		lift_velocity = 0
		notice("ALTTA ENGEL VAR")
	if not s.active(3) and not s.locked:
		var delta = lift_target - s.lift
		lift_velocity = move_toward(
			lift_velocity, sign(delta) * min(1.76, sqrt(2 * 1.24 * abs(delta))), dt * 1.24
		)
		var step = clamp(lift_velocity * dt, -s.lift, 8.74 - s.lift)
		s.lift += step
		if riding:
			human.position.y -= step
		if abs(s.lift - lift_target) < .0001:
			s.locked = true
			lift_velocity = 0.
			sound("click", -6, .6)
	if s.door > .001 and not s.active(1013) and obstructed():
		s.on[1013] = true
	s.door = move_toward(s.door, float(s.active(1013)), dt * .48)
	s.hatch = move_toward(s.hatch, float(s.active(1096)), dt * .76)


func walk(dt):
	if climbing:
		align_time = max(0, align_time - dt)
		var dir = Input.get_axis("back", "forward")
		if align_time <= 0:
			climb = clamp(climb + dir * dt * .258, 0, 1)
		var p = Vector3(
			-1.61, lerp(8.96, 11.54, min(1., climb / .78)), 1.66 - .83 * smoothstep(.78, 1., climb)
		)
		human.position = rig.frame.to_global(entry.lerp(p, smoothstep(0, .55, .55 - align_time)))
		if align_time <= 0 and (dir > 0 and climb >= 1 or dir < 0 and climb <= 0):
			climbing = false
			capsule.disabled = false
			human.velocity = Vector3.ZERO
		return
	var height = move_toward(capsule.shape.height, 1.19 if down("low") else 1.8, dt * 2.3)
	if (
		height <= capsule.shape.height
		or not human.test_move(human.transform, Vector3.UP * (height - capsule.shape.height + .004))
	):
		capsule.shape.height = height
		capsule.position.y = height / 2
	var axis = Input.get_vector("left", "right", "forward", "back")
	var desired = (
		Vector3(axis.x, 0, axis.y).rotated(Vector3.UP, head)
		* (1.42 if height < 1.79 else (5.2 if down("fast") else 2.45))
	)
	var vel = human.velocity
	var flat = Vector3(vel.x, 0, vel.z).move_toward(desired, dt * 14)
	vel = flat
	vel.y = human.velocity.y - dt * 13
	if human.is_on_floor():
		vel.y = -.14
		if just("jump") and not near_ladder():
			vel.y = 4.3
		elif flat.length() > .1:
			var future = human.transform
			var step = flat.normalized() * (.06 + flat.length() * dt)
			if human.test_move(future, step) and not human.test_move(future, Vector3.UP * .224):
				future.origin.y += .224
				if not human.test_move(future, step):
					future.origin += step + flat.normalized() * .16
					var collision = KinematicCollision3D.new()
					if (
						human.test_move(future, Vector3.DOWN * .24, collision)
						and collision.get_normal().y > .7
					):
						human.position.y = future.origin.y + collision.get_travel().y
	human.velocity = vel
	human.move_and_slide()
	human.position = human.position.clamp(Vector3(-1998, -5, -1998), Vector3(1998, 20, 1998))
	if human.is_on_floor():
		bob += dt * flat.length() * 3.1
		if bob - last_step > PI:
			last_step = bob
			sound("boot", -19 if human.position.y > .08 else -25, randf_range(.87, 1.11))


func seat(dt):
	transition = max(0, transition - dt)
	var t = transition / 2.1 if leaving else 1. - transition / 2.1
	rig.s.values[292] = smoothstep(0, .32, t) * (1 - smoothstep(.69, 1, t))
	var p = entry + Vector3.UP * (capsule.shape.height - .12)
	p = p.lerp(Vector3(0, 13.12, -1.63), smoothstep(0, .4, t))
	p = p.lerp(Vector3(0, 13.11, -2.42), smoothstep(.35, .74, t))
	p = p.lerp(EYE, smoothstep(.71, 1, t))
	eye.position = rig.frame.to_global(p)
	eye.rotation = Vector3(-.31, rig.frame.global_rotation.y + lerp_angle(entry_angle, 0, t), 0)
	if transition <= 0:
		s.seated = not leaving
		if leaving:
			human.position = rig.frame.to_global(entry)
			human.velocity = Vector3.ZERO
			capsule.disabled = false
			head = rig.frame.global_rotation.y + PI
			pitch = -.1
		else:
			head = 0
			pitch = -.31
		leaving = false


func drive(dt):
	var move = Vector3(Input.get_axis("side_l", "side_r"), 0, Input.get_axis("forward", "back"))
	var turn = Input.get_axis("right", "left")
	if hold == 1673:
		move = Vector3(stick.x, 0, stick.y)
	if hold in [1119, 1142]:
		turn = 1 if hold == 1142 else -1
	var free = down("light") or down("interact")
	if not free:
		head = lerp_angle(head, 0, dt * 8)
		pitch = lerp(pitch, -.31, dt * 7)
	if s.tracking:
		var target = rig.to_local(s.target) - Vector3.UP * 12
		aim = Vector2(
			clamp(atan2(-target.x, -target.z), -1.38, 1.38),
			clamp(atan2(target.y, Vector2(target.x, target.z).length()), -.53, .48)
		)
	if s.cockpit() and s.active(977):
		var rate = dt * clamp(s.pressure / 165., 0, 1) * (.7 + .5 * s.values[1588])
		rig.yaw = move_toward(rig.yaw, aim.x, rate * .62)
		rig.pitch = move_toward(rig.pitch, aim.y, rate * .49)
	rig.gait(
		dt,
		move.limit_length() * (3.1 if down("fast") else 1.74) * (.67 + .66 * s.values[1573]),
		turn,
		down("low"),
		down("jump")
	)
	if rig.contact:
		sound("step", -5, randf_range(.86, 1.04))
	if rig.swing >= 0 and rig.stride < dt * 2.3:
		sound("servo", -18, 1.2)
	if down("exit_seat"):
		exit_time += dt
		if exit_time > .6:
			if not s.active(1568) or s.speed > .01 or s.stance > .01 or rig.swing >= 0:
				notice("ÖNCE PARK FRENİ")
			elif s.active(227):
				notice("K • KEMERİ ÇÖZ")
			else:
				leaving = true
				transition = 2.1
				view = 0
			exit_time = 0
	else:
		exit_time = 0
	if s.smoke_time > 5 and not mist.emitting:
		mist.emitting = true
	if s.smoke_time <= 5:
		mist.emitting = false
	if not free and hold < 0 and not mouse_locked:
		if down("primary") and (s.selected < 2 or just("primary")):
			shoot(s.selected)
		if s.burst > 0 and s.cooldown[s.fire_group] <= 0:
			s.burst -= 1
			shoot(s.fire_group, true)
		if down("secondary"):
			shoot(1)
	elif hold in [1303, 1672]:
		shoot(s.selected if hold == 1303 else 1)


func ray(from, to, mask):
	return get_world_3d().direct_space_state.intersect_ray(
		PhysicsRayQueryParameters3D.create(from, to, mask, [human.get_rid()])
	)


func vision():
	sensor.global_transform = rig.frame.global_transform
	sensor.position = rig.frame.to_global(
		[Vector3(0, 12.8, -5.8), Vector3(0, 16.99, -3.6), Vector3(0, 12.2, 5.1)][s.camera]
	)
	sensor.rotate_object_local(Vector3.UP, PI if s.camera == 2 else 0.)
	sensor.rotate_object_local(Vector3.RIGHT, rig.pitch)
	sensor.fov = 42. / s.zoom
	hit = ray(sensor.position, sensor.position - sensor.basis.z * 2000, 5)
	s.range_m = 0 if hit.is_empty() else sensor.position.distance_to(hit.position)


func shoot(j, salvo = false):
	if s.cooldown[j] > 0:
		return
	var err = s.fire_error(j)
	if err:
		return notice(err, .6)
	if s.camera == 2:
		return notice("ARKA KAMERA")
	if j >= 2 and not salvo:
		s.fire_group = j
		s.burst = int(s.values.get(1326, 0.) * 3)
	s.ammo[j] -= 1
	s.cooldown[j] = [1.24, .11, .72, .72][j]
	s.heat[j] += [24, 5, 18, 18][j]
	var start = rig.n[[955, 962, 1153, 1155][j]].to_global(
		[Vector3(0, 0, 5.55), Vector3(0, -.8, 8.63), Vector3(0, 0, 3.9), Vector3(0, 0, 3.9)][j]
	)
	var finish = hit.get("position", sensor.position - sensor.basis.z * 1600)
	field.trace(start, finish, Color("ffd16c"), .11 if j != 1 else .038)
	if not hit.is_empty():
		var payload = s.values.get(1341, .5)
		field.impact(finish, hit.collider, [95, 9, 74, 74][j] * (.82 + payload * .42))
		s.heat[j] += payload * 3
	rig.recoil = .39 if j == 0 else .055
	sound("shot", -11 if j == 1 else -4, 1.6 if j == 1 else .88)


func camera_pose(dt):
	eye.cull_mask = (
		1
		if (s.seated and view != 0) or (not s.seated and not transition and local_feet().y < 6)
		else 3
	)
	if transition > 0:
		return
	if s.seated:
		if view:
			eye.position = rig.to_global(Vector3(12, 11, 23) if view == 1 else Vector3(-15, 7, -22))
			eye.look_at(rig.to_global(Vector3(0, 8, 0)))
			eye.fov = 56
			return
		lean = move_toward(
			lean, .15 if down("lean") or down("interact") and down("secondary") else 0., dt * .56
		)
		eye.position = rig.frame.to_global(
			(
				EYE
				+ Vector3(
					sin(-head) * lean,
					(s.values[3413] - .5) * .14 - rig.recoil * .04,
					-cos(head) * lean
				)
			)
		)
		eye.basis = rig.frame.global_basis * Basis(Vector3.UP, head) * Basis(Vector3.RIGHT, pitch)
		eye.fov = lerp(eye.fov, 79. - (inspection if down("interact") else 0.), dt * 8)
	else:
		eye.position = (
			human.position
			+ (
				Vector3.UP
				* (
					capsule.shape.height
					- .12
					+ sin(bob) * .018
					+ sin(s.clock * 32) * lift_velocity * .0015
				)
			)
		)
		eye.rotation = Vector3(pitch, head, 0)
		eye.fov = lerp(eye.fov, 44. if down("secondary") else 74. - inspection, dt * 9)


func focus():
	current = -1
	if transition > 0 or climbing or (s.seated and (view != 0 or not down("interact"))):
		return
	var to = eye.position - eye.basis.z * (1.97 if s.seated else 1.86)
	var result = ray(eye.position, to, 2)
	if result:
		current = result.collider.get_meta("id")
		if s.seated and current in [3401, 1673, 1304]:
			var more = PhysicsRayQueryParameters3D.create(
				eye.position, to, 2, [result.collider.get_rid()]
			)
			var child = get_world_3d().direct_space_state.intersect_ray(more)
			if child:
				current = child.collider.get_meta("id")
			elif current == 3401:
				current = -1
		if current == 3404 and s.active(3404):
			current = -1
		if current == 3401 and local_feet().y < 11:
			current = -1
		if current == 12 and local_feet().y > 8.6:
			current = 2
		if current == 12 and s.lift > 8.7 and abs(local_feet().x) < 1.2:
			current = 11
	if s.seated:
		return
	var p = local_feet()
	if p.y < 8.4 and p.y > 1 and s.lift > 0 and abs(p.x) < 1.12 and p.z > 3 and current < 0:
		current = (11 if s.lift < 4.37 else 2) if s.active(3) else 3
	if current < 0:
		if p.y < .55 and abs(p.x) < 1.62 and p.z > 3.1 and p.z < 6.6:
			current = 11 if s.lift > 8.68 and p.z < 4.66 else 12
		elif near_ladder():
			current = 3400
		elif p.y > 11.3 and p.z < -.52 and abs(p.x) < .88:
			current = 3401
		elif (
			p.y > 8.5
			and p.y < 9.45
			and abs(p.x) < .83
			and p.z > 1.35
			and (p.z > 2.9 or eye.basis.z.z < -.35)
		):
			current = 1013


func checklist():
	var steps = [
		[
			"Asansör • E çağır / bin / E yükselt",
			s.locked and s.lift == 0 and local_feet().y > 8 or s.seated
		],
		["Arka kapıyı içeriden kapat", s.door == 0 and not s.active(1013)],
		["Sağ giriş • Ana batarya", s.active(967)],
		["RESET • Yardımcı güç", s.aux()],
		["Sağ pano 05 • 1.2 ve 1.3 pompalar", s.flow > 30],
		["P-03 • TEST   /   ONAY", s.check >= 2 and s.active(1071)],
		["Üretim kararlı • %d %%" % (100 * s.rpm), s.stable()],
		["05 • 1.4 ana bara", s.bus()],
		["1.5 hidrolik • %03d bar" % s.pressure, s.pressure > 100],
		["1.6 fan / 1.7 sensör / 2.1 işlemci", s.active(973) and s.active(974) and s.active(975)],
		[
			"2.2–2.7 hatlar, kokpit, optik, besleme",
			(
				s.active(976)
				and s.active(977)
				and s.active(978)
				and s.active(979)
				and s.active(980)
				and s.active(981)
			)
		],
		["3.1–3.7 yardımcılar ve eşanjör", s.active(986)],
		["Giriş • DEVİR", s.active(1010)],
		["Sol arka • Space / W / E koltuk", s.seated],
		["K   Kemer      I   Kokpit gücü", s.active(227) and s.cockpit()],
		["O   Ekranlar      U   Kamera", s.optics()],
		["J   Denge      X   Hareket", s.calibration >= 2 and s.active(1514)],
		["B   Park frenini bırak", not s.active(1568)]
	]
	var t = "GAFTI   /   05      •      F1\n\n"
	for row in steps:
		t += ("✓   " if row[1] else "·    ") + row[0] + "\n"
	return (
		t
		+ "\nWASD   Hareket     Q/E   Yan adım\nAlt   Kumanda     F   Bakış     ↑   Eğil\nG   Emniyet     Space   Sabitle     1–4   Silah\nV   Görünüş     Y   Kalk     F6   Sıfırla"
	)


func _physics_process(dt):
	if paused:
		return
	if transition <= 0:
		if s.seated:
			drive(dt)
		else:
			walk(dt)
	s.tick(dt, min(1, s.speed * .28 + abs(s.turning) + rig.recoil))
	boarding(dt)
	if transition > 0:
		seat(dt)
	rig.animate(dt, min(1, dt * 19))
	vision()
	camera_pose(dt)
	focus()
	update_displays(dt)
	dot.visible = not s.seated or down("interact") and not view
	hint.text = ("ALT  •  " if s.seated else "E  •  ") + title(current) if current >= 0 else ""
	if s.seated and not view and not down("interact") and s.display() and not s.optics():
		hint.text = "U   Dış kamera"
	if s.seated and not view and not down("interact") and not s.display():
		hint.text = (
			"K   Kemer"
			if not s.active(227)
			else (
				"I   Kokpit gücü"
				if not s.cockpit()
				else ("O   Ekranları başlat" if not s.active(339) else "Dahili test…")
			)
		)
	if climbing:
		hint.text = "W   ↑      /      S   ↓"
	if manual:
		list.text = checklist()
	list.visible = manual
	alert_time -= dt
	if alert_time <= 0:
		status.text = ""
