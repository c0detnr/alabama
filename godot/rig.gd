extends Node3D
var n = {}
var base = {}
var parts = {}
var controls = {}
var links = []
var angles = {}
var areas = []
var frame = Node3D.new()
var legs = []
var phase = 0.
var swing = -1
var stride = 0.
var velocity = Vector3.ZERO
var yaw = 0.
var pitch = 0.
var recoil = 0.
var crouch = 0.
var s
var pulleys = []
var lift_lamps = []
var indicators = {}
var foot_switches = {}
var locks = []
var deck_lights = []
var beams = []
var loop_audio = {}
var contact = false


func setup(plant):
	s = plant
	var model = preload("res://v5.glb").instantiate()
	add_child(model)
	model.rotation.y = PI
	for item in model.find_children("*", "Node3D", true, false):
		var e = item.get_meta("extras", {})
		if not e.has("v5"):
			continue
		var i = int(e.v5)
		n[i] = item
		if (
			item is MeshInstance3D
			and (i in range(14, 947) or i in range(1106, 1152) or i in range(1156, 1713))
		):
			item.layers = 2
			if item.get_aabb().size.length() < .6:
				item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		base[i] = item.transform
		parts[e.original] = item
		if e.has("anchor"):
			links.append(item)
		if e.has("interaction_id"):
			controls[i] = e
	assert(n.size() == 1755 and controls.size() == 240)
	n[1724].add_child(frame)
	frame.position.y = -7.8
	frame.rotation.y = PI
	for offset in [0, 14]:
		var thigh = n[1739 + offset]
		var knee = n[1737 + offset]
		var ankle = n[1735 + offset]
		var foot = n[1734 + offset]
		legs.append(
			{
				"hip": thigh,
				"knee": knee,
				"ankle": ankle,
				"foot": foot,
				"rest": foot.global_transform,
				"plant": foot.global_transform,
				"start": foot.global_transform,
				"end": foot.global_transform,
				"a": knee.global_position - thigh.global_position,
				"b": ankle.global_position - knee.global_position,
				"upper": thigh.global_basis,
				"lower": knee.global_basis,
				"ankle_basis": ankle.global_basis,
				"offset": foot.global_position - ankle.global_position
			}
		)
	collisions()
	mechanisms()
	for id in ["lift", "core", "pump"]:
		var sound = AudioStreamPlayer3D.new()
		(n[12] if id == "lift" else frame).add_child(sound)
		sound.position = (
			Vector3(0, 0, -1)
			if id == "lift"
			else (Vector3(-1.1, 10, -.7) if id == "pump" else Vector3(0, 10, -1))
		)
		sound.stream = load("res://audio/" + id + ".wav")
		sound.stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		sound.stream.loop_end = sound.stream.data.size() / 2
		sound.unit_size = 5
		loop_audio[id] = sound
	animate(0, 1)


func shape(parent, p, size, id = -1):
	var b = StaticBody3D.new()
	parent.add_child(b)
	b.position = p
	b.collision_layer = 1 if id < 0 else 2
	b.collision_mask = 0
	if id >= 0:
		b.set_meta("id", id)
		areas.append(b)
	var c = CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = size
	b.add_child(c)
	return b


func collisions():
	# Split floor around the actual companionway, keep the rear threshold open.
	for a in [
		[0, 8.83, .47, 4.46, .26, 5.08],
		[0, 11.40, -1.42, 4.48, .2, 5.26],
		[.56, 11.4, 1.86, 3.34, .2, 1.5],
		[0, 11.58, -1.48, 1.08, .16, 1.05],
		[0, 14.08, 0, 5, .3, 6],
		[0, 10, -1.9, 4.6, 2, .88],
		[0, 12.75, 2.52, 4.5, 2.5, .36],
		[0, 12, -3.48, 3.7, 1, 1.12],
		[0, 12.18, -2.3, .66, 1.29, .91],
		[0, 13.33, -2.85, 1.5, .52, .75],
		[1, 10, 1.16, .71, 2, .57],
		[1.91, 10, -.31, .68, 2.12, 2.6],
		[-1.83, 10, -.62, .96, 2.1, 2.93],
		[-1.97, 10, 1.06, .44, 2, .42],
		[1.04, 10.12, -1.18, .55, .9, .47],
		[-1.61, 10.2, 2.27, 1.12, 2.45, .22],
		[-1.02, 12, 1.85, .09, 1.08, 1.29]
	]:
		shape(frame, Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]))
	for side in [-1, 1]:
		shape(frame, Vector3(side * 2.29, 11.4, .18), Vector3(.22, 5, 5.65))
		shape(frame, Vector3(side * 1.62, 10, 2.78), Vector3(1.68, 2.46, .52))
		shape(frame, Vector3(side * 1.92, 12.62, -.4), Vector3(.63, 2.18, 1.85))
		shape(frame, Vector3(side * .72, 11.97, -2.57), Vector3(.65, .97, 1.46))
		shape(n[12], Vector3(side * 1.03, .48, -.83), Vector3(.108, 1, 1.45))
		shape(n[12], Vector3(side * .956, .99, -1.56), Vector3(.32, .22, .18), 12)
	shape(n[12], Vector3(0, -.043, -.828), Vector3(2.15, .153, 1.66))
	shape(n[12], Vector3(.99, .84, -1.1), Vector3(.236, .51, .37))
	for i in [1013, 1016, 1096, 995, 996, 1001, 1008]:
		var box = n[i].get_aabb()
		shape(n[i], box.get_center(), box.size * Vector3(1, .99, .84))
	for j in [0, 14]:
		for i in [1729, 1731, 1733, 1734, 1735, 1737, 1739]:
			var part = n[i + j]
			var b = StaticBody3D.new()
			part.add_child(b)
			var c = CollisionShape3D.new()
			c.shape = part.mesh.create_convex_shape(true, true)
			b.add_child(c)
	for i in controls:
		var item = n[i]
		var e = controls[i]
		if e.control_type in ["fan", "wiper", "gauge", "needle", "lift"]:
			continue
		var box = AABB(Vector3.ZERO, Vector3.ZERO)
		if item is MeshInstance3D:
			box = item.get_aabb()
		elif i != 292:
			for m in item.find_children("*", "MeshInstance3D", true, false):
				if m.get_parent() == item:
					box = box.merge(m.transform * m.get_aabb())
		if i in [1304, 1673]:
			box = AABB(Vector3(-.027, .026, -.034), Vector3(.054, .129, .068))
		var minsize = .049 if i >= 966 and i <= 1096 or i in [2, 3, 11] else .022
		if i == 292:
			continue
		shape(item, box.get_center(), box.size.max(Vector3.ONE * minsize) + Vector3.ONE * .005, i)
	shape(frame, Vector3(-1.62, 10.52, 2.23), Vector3(.84, 2, .2), 3400)
	shape(frame, Vector3(0, 12.33, -2.04), Vector3(.61, 1.15, .46), 3401)
	shape(n[80], Vector3(.356, .3, .29), Vector3(.3, .28, .91), 3402)
	shape(n[20], Vector3.ZERO, Vector3(.37, .37, .41), 3403)
	shape(frame, Vector3(-1.9, 10.1, .97), Vector3(.45, .76, .52), 3402)
	shape(n[36], Vector3(-.205, .17, -.134), Vector3(.38, .065, .136), 3412)
	for i in [88, 90]:
		shape(n[i], Vector3.ZERO, Vector3(.49, 1.5, 1.09), 3416)


func lamp(parent, p, color, radius):
	var l = OmniLight3D.new()
	parent.add_child(l)
	l.position = p
	l.light_color = color
	l.omni_range = radius
	return l


func mechanisms():
	# Reuse the lift station on the rear armour of the left heel.
	var station = Node3D.new()
	n[1734].add_child(station)
	station.position = Vector3(-.64, -.41, -2.58)
	for i in [8, 2, 3, 11]:
		var copy = MeshInstance3D.new()
		station.add_child(copy)
		copy.mesh = n[i].mesh
		copy.position = (
			Vector3(0, -9.739, 0) if i == 8 else Vector3(0, n[i].global_position.y - 9.739, -.024)
		)
		if i != 8:
			foot_switches[i] = copy
			shape(copy, Vector3.ZERO, Vector3(.095, .098, .052), 12 if i == 2 else i)
	for i in [1030, 1093, 996, 1001, 161]:
		for k in n[i].mesh.get_surface_count():
			var mat = n[i].mesh.surface_get_material(k)
			if mat.resource_name in ["M5 Status", "B5 Durum"]:
				var led = mat.duplicate()
				led.emission_enabled = true
				indicators[i] = led
				n[i].set_surface_override_material(k, led)
	for side in [-1, 1]:
		lift_lamps.append(lamp(n[12], Vector3(.91 * side, 1.21, -1.49), Color.ORANGE, 1.1))
		var l = SpotLight3D.new()
		frame.add_child(l)
		l.position = Vector3(2 * side, 10, -4.8)
		l.spot_range = 105
		l.spot_angle = 19
		l.light_energy = 26
		l.rotation.x = -.14
		beams.append(l)
	for p in [
		Vector3(0, 10.86, .45),
		Vector3(-1.46, 12.65, 1.63),
		Vector3(0, 13.51, -.27),
		Vector3(0, 12.87, -2.33),
		Vector3(0, 10.65, 3.4)
	]:
		deck_lights.append(lamp(frame, p, Color.WHITE, 3.6))
	# Separate rigid groups inside V5's batched meshes without touching the source.
	pulleys = separate(
		1043,
		[Vector3(.969, 12.75, -3.88), Vector3(-.969, 12.75, -3.88)],
		func(p): return 0 if p.y < 12 else (1 if p.x > 0 else 2)
	)
	for i in [1013, 1016]:
		var x = .399 if i == 1013 else -.399
		locks.append(
			separate(
				i,
				[Vector3(x, -.01, -.227)],
				func(p): return int(p.z < -.20 and abs(p.y) < .065 and abs(p.x - x) < .16)
			)[0]
		)
	barrels = separate(959, [Vector3(0, -.79, 5)], func(p): return int(p.z > 4.7))[0]
	var pivots = [
		Vector3(-.221, .179, -.2),
		Vector3(-2.078, .31, 0),
		Vector3(-1.244, .31, 0),
		Vector3(-.609, .33, .283),
		Vector3(-.609, .33, .546)
	]
	service = separate(
		80,
		pivots,
		func(p):
			if p.x < -1.22 and p.y > .255 and p.z > -.7 and p.z < .69:
				return 2 if p.x < -1.661 else 3
			if p.x > -.29 and p.x < -.15 and p.y > .135 and p.z < -.035 and p.z > -.46:
				return 1
			if p.x < -.165 and p.x > -1.05 and p.y > .28 and p.z > .15 and p.z < .68:
				return 4 if p.z < .41 else 5
			return 0
	)
	for j in 5:
		var center = [
			Vector3.ZERO, Vector3(.202, 0, .02), Vector3(-.202, 0, .02), Vector3.ZERO, Vector3.ZERO
		][j]
		var size = [
			Vector3(.12, .12, .4),
			Vector3(.39, .14, 1.3),
			Vector3(.39, .14, 1.3),
			Vector3(.8, .21, .23),
			Vector3(.8, .21, .23)
		][j]
		shape(service[j], center, size, 3404 if j == 0 else 3430 + j)
		if j > 0:
			shape(service[j], center, size * .92)
	for i in [73, 74, 78, 79]:
		n[i].reparent(service[[73, 74, 78, 79].find(i) + 1])
	for side in [-1, 1]:
		var j = 0 if side > 0 else 14
		add_ram(
			n[1739 + j],
			n[1737 + j],
			Vector3(2.23 * side, .36, 1.43),
			Vector3(3.06 * side, -2.21, 2.01),
			.19
		)
		for k in [-1, 1]:
			add_ram(
				n[1735 + j],
				n[1734 + j],
				Vector3(.16 * side + k * .48, .12, 1.67),
				Vector3(.39 * side + k * .48, -1.52, 2.46),
				.115
			)


var service = []
var barrels
var rams = []


func separate(i, centers, classify):
	var pivots = []
	var groups = [ArrayMesh.new()]
	for origin in centers:
		var node = Node3D.new()
		n[i].add_child(node)
		node.position = origin
		pivots.append(node)
		groups.append(ArrayMesh.new())
	var mesh = n[i].mesh
	for k in mesh.get_surface_count():
		var arrays = mesh.surface_get_arrays(k)
		var indices = arrays[Mesh.ARRAY_INDEX]
		var vertices = arrays[Mesh.ARRAY_VERTEX]
		var bins = []
		for g in groups:
			bins.append(PackedInt32Array())
		for t in range(0, indices.size(), 3):
			var p = (
				(vertices[indices[t]] + vertices[indices[t + 1]] + vertices[indices[t + 2]]) / 3.
			)
			var group = classify.call(p)
			bins[group].append_array(indices.slice(t, t + 3))
		for g in groups.size():
			if bins[g].is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = bins[g]
			var out = groups[g]
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			out.surface_set_material(out.get_surface_count() - 1, mesh.surface_get_material(k))
	n[i].mesh = groups[0]
	for j in pivots.size():
		var m = MeshInstance3D.new()
		pivots[j].add_child(m)
		m.position = -centers[j]
		m.mesh = groups[j + 1]
		m.layers = n[i].layers
		assert(m.mesh.get_surface_count() > 0)
	return pivots


func add_ram(upper, lower, a, b, r):
	var socket = Node3D.new()
	upper.add_child(socket)
	socket.position = a
	var end = Node3D.new()
	lower.add_child(end)
	end.global_position = upper.to_global(b)
	var length = a.distance_to(b)
	for section in [
		[0, .52, 1.0],
		[.03, .06, 1.16],
		[.415, .09, 1.13],
		[.502, .038, .91],
		[.28, .72, .65],
		[.9, .1, .91]
	]:
		var m = MeshInstance3D.new()
		socket.add_child(m)
		var tube = CylinderMesh.new()
		tube.top_radius = r * section[2]
		tube.bottom_radius = tube.top_radius
		tube.height = length * section[1]
		m.mesh = tube
		m.position.y = length * (section[0] + section[1] * .5)
		var mat = StandardMaterial3D.new()
		mat.albedo_color = Color("abb2ac") if section[2] < .8 else Color("373c37")
		mat.metallic = .84
		mat.roughness = .22 if section[2] < .8 else .51
		m.material_override = mat
		if section[0] > .52:
			m.reparent(end, false)
			m.position.y -= length
	rams.append([socket, end])
	link_rams()


func link_rams():
	for pair in rams:
		var d = (pair[1].global_position - pair[0].global_position).normalized()
		pair[0].global_basis = Basis(Quaternion(Vector3.UP, d))
		pair[1].global_basis = pair[0].global_basis


func rotate_part(i, axis, value):
	n[i].basis = base[i].basis * Basis(axis, value)


func gait(dt, move, turn, low, brace):
	var force = clamp((s.pressure - 85) / 100., 0., 1.) if not s.error_for(3405) else 0.
	s.braced = (
		brace
		and s.active(978)
		and s.calibration >= 2
		and velocity.length() < .1
		and abs(s.turning) < .015
		and swing < 0
	)
	var command = move * force * s.stance if not brace else Vector3.ZERO
	velocity = velocity.move_toward(command, dt * (2.3 if force > 0 else 4.))
	s.turning = move_toward(s.turning, turn * force * .31 if not brace else 0., dt * .43)
	rotate_y(s.turning * dt)
	position += basis * velocity * dt
	position = position.clamp(Vector3(-1950, 0, -1950), Vector3(1950, 0, 1950))
	s.speed = velocity.length()
	s.pos = position
	s.heading = fposmod(-rotation_degrees.y, 360)
	var moving = s.speed > .03 or abs(s.turning) > .005
	crouch = move_toward(crouch, 1 if low or brace else 0, dt * .86)
	contact = false
	if swing < 0:
		var j = int(phase) % 2
		var leg = legs[j]
		if moving or leg.plant.origin.distance_to(global_transform * leg.rest.origin) > .06:
			swing = j
			leg.start = leg.plant
			var predicted = global_transform
			predicted.origin += basis * velocity * .78
			predicted.basis = predicted.basis.rotated(Vector3.UP, s.turning * .78)
			leg.end = predicted * leg.rest
	if swing >= 0:
		stride = min(1, stride + dt * (1.44 + s.speed * .23))
		var leg = legs[swing]
		var t = smoothstep(0, 1, stride)
		leg.plant = leg.start.interpolate_with(leg.end, t)
		leg.plant.origin.y += sin(t * PI) * .54
		if stride >= 1:
			phase += 1
			swing = -1
			stride = 0
			contact = true
	var sway = sin((phase + stride) * PI)
	n[1754].position = (
		base[1754].origin
		+ Vector3(sway * .155, .16 * s.stance - .68 * crouch - .105 * abs(sway), 0)
	)
	rotate_part(1754, Vector3.BACK, sway * .018)
	for j in 2:
		var leg = legs[j]
		var target = leg.plant.origin - leg.plant.basis * leg.rest.basis.inverse() * leg.offset
		var delta = target - leg.hip.global_position
		var length = clamp(delta.length(), .1, leg.a.length() + leg.b.length() - .001)
		var axis = delta.normalized()
		var along = (
			(leg.a.length_squared() - leg.b.length_squared() + length * length) / (2 * length)
		)
		var bend = (basis * Vector3.FORWARD).slide(axis).normalized()
		var upper = axis * along + bend * sqrt(max(0, leg.a.length_squared() - along * along))
		leg.hip.global_basis = (
			Basis(Quaternion(leg.a.normalized(), basis.inverse() * upper.normalized())).rotated(
				Vector3.UP, rotation.y
			)
			* leg.upper
		)
		var lower = target - leg.knee.global_position
		leg.knee.global_basis = (
			basis
			* Basis(Quaternion(leg.b.normalized(), basis.inverse() * lower.normalized()))
			* leg.lower
		)
		leg.ankle.global_basis = leg.plant.basis * leg.rest.basis.inverse() * leg.ankle_basis
		leg.foot.global_basis = leg.plant.basis
		for toe in 3:
			rotate_part(
				1729 + j * 14 + toe * 2,
				Vector3.RIGHT,
				.19 * sin(stride * TAU) * (.9 + .1 * toe) if swing == j else 0.
			)
	link_rams()
	rotate_part(1724, Vector3.UP, yaw)
	for i in [957, 963, 1099, 1102]:
		rotate_part(i, Vector3.RIGHT, -pitch * .35)
	for i in [956, 962]:
		n[i].basis = Basis(Vector3.RIGHT, -pitch * .65)
	for i in [1153, 1155]:
		rotate_part(i, Vector3.RIGHT, -pitch)
	recoil = move_toward(recoil, 0, dt * .94)
	n[955].position = base[955].origin - Vector3.BACK * recoil


func readout(i):
	match i:
		98, 989, 1063:
			return s.amps / 320
		101, 928, 990, 1062:
			return s.volts / 32
		861, 1066:
			return s.pressure / 250
		1067:
			return s.charge
		885:
			return s.rpm
		907, 1070:
			return s.temp / 130
		1064, 1065:
			return s.bottles / 2.
		1068, 1069:
			return s.flow / 120
	return 0.


var pressed = -1
var pulse = {}


func animate(dt, blend):
	for i in foot_switches:
		foot_switches[i].position.z = (
			-.018 if pulse.get(12 if i == 2 else i, 0) > s.clock else -.024
		)
	for i in indicators:
		var lit = {
			1030: s.active(967),
			996: s.bus(),
			1001: s.aux(),
			161: s.cockpit(),
			1093: s.locked and s.lift == 0
		}[i]
		var color = Color("68ffc2") if lit else Color("121a17")
		if i == 1093 and (s.door > .01 or not lit):
			color = Color("ff6727")
		indicators[i].albedo_color = color
		indicators[i].emission = color * (1.3 if lit or i == 1093 or s.test_time > 0 else 0.)
	n[12].position.y = base[12].origin.y - s.lift
	for lock in locks:
		lock.rotation.z = smoothstep(0, .19, s.door) * PI * .5
	service[0].visible = not s.active(3404)
	for j in [1, 2]:
		service[j].rotation.z = move_toward(
			service[j].rotation.z, (1.24 if j == 1 else -1.24) * int(s.active(3430 + j)), dt * 1.7
		)
	for j in [3, 4]:
		service[j].position.y = move_toward(
			service[j].position.y, .33 + .24 * int(s.active(3430 + j)), dt * .51
		)
	if s.cooldown[1] > 0:
		barrels.rotation.z += dt * 17
	n[303].position.y = base[303].origin.y + (s.values[3413] - .5) * .14
	for p in pulleys:
		p.rotation.x = s.lift / .45
	for i in controls:
		var e = controls[i]
		if i == 12:
			continue
		var k = s.key(i)
		var v = s.values.get(k, float(s.active(k)))
		var angle = e.min + e.max if v else 0.
		match e.control_type:
			"needle", "gauge":
				angle = (
					lerp(float(e.min), float(e.max), clamp(readout(i), 0., 1.))
					+ sin(s.clock * 41) * s.rpm * .42
				)
			"fan":
				angle = (
					fmod(angles.get(i, 0.) + dt * 870 * s.values[114], 360)
					if s.aux() and s.active(973)
					else angles.get(i, 0.)
				)
			"wiper":
				angle = (
					(e.min + e.max) * (.5 - .5 * cos(s.clock * 4))
					if s.bus() and s.active(985) and s.active(1682)
					else 0
				)
			"button", "push":
				angle = (
					e.min
					if i == pressed or pulse.get(i, 0) > s.clock or (i >= 103 and i <= 112 and v)
					else 0
				)
			"rotary", "valve", "vent", "breaker", "toggle", "harness":
				if i == 1373:
					v = s.selected / 3.
				if i in [21, 22]:
					v = (s.radio_channels[i - 21] - 1) / 15.
				if i == 1356:
					v = (s.channel - 1) / 15.
				if i == 1276:
					v = (s.zoom - 1) / 7.
				if e.max > 0 and e.min < 0:
					angle = lerp(float(e.min), float(e.max), float(v))
			"door":
				if i in [1013, 1016]:
					angle = (e.min + e.max) * (1 - smoothstep(0, 1, s.door))
			"hatch":
				angle = e.min * (1 - smoothstep(0, 1, s.hatch))
			"joystick":
				angle = clamp(-velocity.z * 4 if i == 1673 else pitch * 20, -10, 10)
			"pedal":
				angle = clamp(s.turning * (45 if i == 1119 else -45), -5, 13)
			"trigger":
				angle = 12 if s.cooldown[1 if i == 1672 else s.selected] > 0 else 0
		if i in [861, 885, 907, 928] and not s.active(940):
			angle = e.min
		if i in [91, 92] and s.active(i):
			angle = -45
		if i == 292:
			angle = -74 * s.values.get(292, 0.)

		var axis = {"X": Vector3.RIGHT, "Y": Vector3.FORWARD, "Z": Vector3.UP}[e.axis]
		if e.control_type in ["slide", "push", "button"]:
			if e.control_type == "slide":
				angle = lerp(float(e.min), float(e.max), float(v))
			n[i].position = n[i].position.lerp(base[i].origin + base[i].basis * axis * angle, blend)
		else:
			if i in [1013, 1016, 1096] or e.control_type == "fan":
				angles[i] = angle
			else:
				angles[i] = lerp(float(angles.get(i, 0)), float(angle), blend * .65)
			rotate_part(i, axis, deg_to_rad(angles[i]))
	for i in [1673, 1304]:
		n[i].basis *= Basis(
			Vector3.FORWARD,
			clamp(s.turning * .54 + velocity.x * .062 if i == 1673 else yaw * .13, -.174, .174)
		)
	for rod in links:
		var e = rod.get_meta("extras")
		var d = rod.get_parent().to_local(parts[e.anchor].global_position) - rod.position
		rod.basis = Basis(Quaternion(Vector3.FORWARD, d.normalized()))
		if e.has("span"):
			rod.scale.z = d.length() / e.span
	for i in [1713, 1716]:
		if s.active(986):
			n[i].rotate_object_local(Vector3.BACK, dt * s.flow * .13)
	for j in deck_lights.size():
		var l = deck_lights[j]
		var emergency = s.active(96) or s.fault != ""
		l.light_color = Color("ff5930") if emergency else Color("ffe7bf")
		l.light_energy = (
			[.95, .52, .85, .35, .44][j]
			* (
				1.
				if j in [1, 4] or emergency or s.test_time > 0
				else (s.values[118] * 1.9 if s.aux() and s.active(983) else .12)
			)
		)
	for l in lift_lamps:
		l.light_color = Color("74ffc1") if s.locked else Color.ORANGE_RED
	for l in lift_lamps:
		l.light_energy = .3 if s.locked else (.8 + .8 * sin(s.clock * 10))
	for l in beams:
		l.visible = s.bus() and s.active(984) and s.active(3411)
	for id in loop_audio:
		var a = loop_audio[id]
		var amount = s.rpm if id == "core" else float(not s.locked and not s.active(3))
		if id == "pump":
			amount = s.flow / 120.
		if amount > 0:
			a.volume_db = (-24 if id == "pump" else -13) + amount * 5
			a.pitch_scale = .55 + amount * .45 + s.load_ratio * .12
			if not a.playing:
				a.play()
		else:
			a.stop()
