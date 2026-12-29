extends Node3D
var marks = []


func _ready():
	var env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky = ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("4879ae")
	sky.sky_horizon_color = Color("d4e3ee")
	sky.ground_horizon_color = sky.sky_horizon_color
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("d6e0ea")
	env.ambient_light_energy = .44
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_density = .00073
	env.fog_light_color = Color("ced9de")
	var sky_node = WorldEnvironment.new()
	add_child(sky_node)
	sky_node.environment = env
	var sun = DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-51, 138, 0)
	sun.light_color = Color("fff1db")
	sun.light_energy = 1.85
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 85
	sun.shadow_bias = .035
	var floor_mesh = MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	floor_mesh.mesh.size = Vector2(4000, 4000)
	var mat = ShaderMaterial.new()
	mat.shader = preload("res://ground.gdshader")
	floor_mesh.material_override = mat
	add_child(floor_mesh)
	var b = StaticBody3D.new()
	add_child(b)
	var c = CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = Vector3(4000, .2, 4000)
	c.position.y = -.1
	b.add_child(c)
	for d in [100, 250, 500, 1000]:
		var m = StaticBody3D.new()
		add_child(m)
		m.position = Vector3([0, 24, -68, 165][marks.size()], 7, -d)
		m.collision_layer = 4
		m.set_meta("hp", 100)
		marks.append(m)
		var shape = CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(12, 14, .45)
		m.add_child(shape)
		var board = MeshInstance3D.new()
		m.add_child(board)
		board.mesh = BoxMesh.new()
		board.mesh.size = shape.shape.size
		board.material_override = StandardMaterial3D.new()
		board.material_override.albedo_color = Color("303b3c")
		var sign = Label3D.new()
		m.add_child(sign)
		sign.position = Vector3(0, 1, .24)
		sign.pixel_size = .05
		sign.font_size = 52
		sign.modulate = Color("ffba57")
		sign.text = "◎\n%d m" % d


func trace(a, b, color, r = .055):
	var tracer = MeshInstance3D.new()
	add_child(tracer)
	tracer.mesh = CylinderMesh.new()
	tracer.mesh.top_radius = r
	tracer.mesh.bottom_radius = r
	tracer.mesh.height = max(.01, a.distance_to(b))
	tracer.position = (a + b) / 2
	tracer.basis = Basis(Quaternion(Vector3.UP, (b - a).normalized()))
	tracer.material_override = StandardMaterial3D.new()
	tracer.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tracer.material_override.albedo_color = color
	get_tree().create_timer(.085).timeout.connect(tracer.queue_free)


func impact(point, collider, damage):
	var flash = OmniLight3D.new()
	add_child(flash)
	flash.position = point + Vector3.UP
	flash.light_color = Color.ORANGE
	flash.light_energy = 24
	flash.omni_range = 12
	for i in 9:
		trace(
			point,
			point + Vector3(randf_range(-2, 2), randf_range(0, 3), randf_range(-2, 2)),
			Color.ORANGE,
			.075
		)
	get_tree().create_timer(.18).timeout.connect(flash.queue_free)
	if is_instance_valid(collider) and collider.has_meta("hp"):
		var hp = max(0, collider.get_meta("hp") - damage)
		collider.set_meta("hp", hp)
		collider.get_child(2).text = "◎\n%d %%" % hp
		if hp == 0:
			collider.visible = false
			collider.collision_layer = 0
			await get_tree().create_timer(6).timeout
			collider.set_meta("hp", 100)
			collider.get_child(2).text = "◎\n100 %"
			collider.visible = true
			collider.collision_layer = 4
