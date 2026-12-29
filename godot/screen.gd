extends Node2D
var s
var page = 0
var feed
var filter = ShaderMaterial.new()


func _ready():
	filter.shader = preload("res://sensor.gdshader")


var ink = Color("9bf4c6")
var dim = Color("387267")
var amber = Color("ffd277")
var width = 400.
var h = 280.
var font = ThemeDB.fallback_font


func label(x, y, msg, size = 16, color = ink):
	draw_string(font, Vector2(x, y), str(msg), HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func line(a, b, c = dim, w = 1.):
	draw_line(a, b, c, w, true)


func bar(x, y, fraction, w = 135.):
	draw_rect(Rect2(x, y, w, 6), dim)
	draw_rect(Rect2(x, y, w * clamp(fraction, 0., 1.), 6), ink)


func _draw():
	draw_rect(Rect2(0, 0, width, h), Color("04100f"))
	if page == 3:
		if not s.aux():
			return
		label(
			12,
			35,
			(
				"P-03    /    "
				+ (
					"ÇALIŞIYOR"
					if s.stable()
					else (
						"ÖN TEST %d %%" % int(s.check * 50)
						if not s.active(1071)
						else "BAŞLAT %d %%" % int(100 * s.rpm)
					)
				)
			),
			23
		)
		label(12, 78, "%03d kW      %04.1f °C" % [s.output, s.temp], 26)
		label(12, 120, "%03d L/dk    %04.1f bar" % [s.flow, s.flow * .057], 24)
		label(12, 164, "%05.1f V       %03d A" % [s.volts, s.amps], 25)
		label(12, 201, s.fault if s.fault else "HİDROLİK    %03d bar" % s.pressure, 20, amber)
		return
	if page == 4:
		if not s.bus() or not s.active(988):
			return
		var scale_map = .064 * (1 + 3 * (s.values[39] + s.values[40]))
		var center = Vector2(310, 153) + Vector2(s.values[37] - .5, s.values[38] - .5) * 250
		for k in range(-8, 9):
			var a = k * 250 * scale_map
			line(center + Vector2(a, -280), center + Vector2(a, 280))
			line(center + Vector2(-340, a), center + Vector2(340, a))
		var pos = center + Vector2(s.pos.x, s.pos.z) * scale_map
		draw_circle(pos, 6, amber)
		line(pos, pos + Vector2.UP.rotated(deg_to_rad(s.heading)) * 28, amber, 3)
		for marker in [
			Vector2(0, -100), Vector2(24, -250), Vector2(-68, -500), Vector2(165, -1000)
		]:
			draw_circle(center + marker * scale_map, 3, ink)
		label(
			14,
			26,
			"SEYİR     /     X %04d     Z %04d      HDG %03d°" % [s.pos.x, s.pos.z, s.heading],
			20
		)
		return
	if page == 5:
		if s.aux() and s.active(982):
			label(
				9, 36, ("UHF" if s.radio_band == 0 else "VHF") + "    /   CH %02d" % s.channel, 24
			)
			label(
				9,
				75,
				(
					"VOL %02d     SQL %02d"
					% [s.radio_volume * 99, s.values.get(23 + s.radio_band, 0.) * 99]
				),
				21
			)
		return
	if (
		not s.cockpit()
		or not s.active(339)
		or page == 0 and not s.active(558)
		or page == 2 and not s.active(529)
	):
		return
	if s.boot < 3:
		label(24, 106, "GFT 05    /    DAHİLİ TEST", 20)
		bar(24, 136, s.boot / 3., width - 48)
		label(24, 180, ["BARA", "VERİ YOLU", "OPTİK"][int(s.boot)] + "   OK")
		return
	if page == 1:
		if s.optics():
			filter.set_shader_parameter("mode", s.mode)
			material = filter
			draw_texture_rect(feed, Rect2(0, 0, width, h), false)
		else:
			label(255, 118, "KAMERA KAPALI", 20, amber)
		for y in [0, 247]:
			draw_rect(Rect2(0, y, width, 33), Color(0, .05, .04, .82))
		for j in range(-6, 7):
			line(Vector2(350 + j * 38, 31), Vector2(350 + j * 38, 25 if j % 2 else 19), ink)
		label(16, 22, "OPT %d  /  %s" % [s.camera + 1, ["TV", "NV", "IR"][s.mode]])
		label(315, 18, "%03d°" % s.heading)
		label(550, 22, "%04.1f km/h" % (s.speed * 3.6))
		for j in 4:
			var v = Vector2.RIGHT.rotated(PI * .5 * j)
			line(Vector2(350, 140) + v * 11, Vector2(350, 140) + v * 43, ink, 2)
		draw_circle(Vector2(350, 140), 2, amber)
		if s.tracking:
			draw_rect(Rect2(315, 105, 70, 70), amber, false, 2)
		label(15, 270, "×%.1f     %04d m" % [s.zoom, s.range_m])
		label(300, 270, "TAKİP" if s.tracking else "SERBEST", 16, amber)
		label(510, 270, "KAM   NV   IR   HEDEF")
		return
	label(
		14,
		24,
		("01    /    GÖVDE" if page == 0 else "03    /    SİLAH") + "           GFT   •   05",
		18
	)
	line(Vector2(14, 34), Vector2(385, 34))
	if page == 0:
		for side in [-1, 1]:
			for seg in [
				[0, 72, 39, 85, 19],
				[39, 85, 54, 139, 21],
				[0, 132, 26, 159, 20],
				[26, 159, 33, 195, 17],
				[33, 195, 53, 195, 15]
			]:
				line(
					Vector2(82 + side * seg[0], seg[1]),
					Vector2(82 + side * seg[2], seg[3]),
					ink if s.damage[(0 if seg[1] < 120 else 2) + int(side > 0)] < 50 else amber,
					seg[4]
				)
		draw_rect(Rect2(56, 65, 52, 63), dim)
		draw_rect(Rect2(62, 70, 40, 23), ink)
		var rows = [
			["HİD", "%d bar" % s.pressure, s.pressure / 220],
			["BARA", "%.1f V" % s.volts, s.volts / 30],
			["AKIŞ", "%d L/dk" % s.flow, s.flow / 120],
			["GÜÇ", "%d kW" % s.output, s.output / 250],
			["ISI", "%d °C" % s.temp, s.temp / 110]
		]
		if s.pages[0] % 2:
			rows = [
				["AKÜ", "%d %%" % s.battery, s.battery / 100],
				["AKIM", "%d A" % s.amps, s.amps / 320],
				["YAĞ", "%d %%" % (s.charge * 100), s.charge],
				["YÜK", "%d %%" % (s.load_ratio * 100), s.load_ratio],
				["SENSÖR", "OK" if s.optics() else "—", float(s.optics())]
			]
		for j in rows.size():
			label(175, 58 + 35 * j, rows[j][0])
			label(274, 58 + 35 * j, rows[j][1], 17, Color.WHITE)
			bar(175, 65 + j * 35, rows[j][2], 192)
		label(16, 235, s.warning() if s.warning() else "YÜRÜYÜŞ   /   HAZIR", 17, amber)
		label(16, 267, "SYS     ELK     HİD     FAN     PARK", 15)
	else:
		for j in 4:
			var y = 64 + 34 * j
			label(
				15,
				y,
				("›  " if j == s.selected else "   ") + s.WEAPONS[j],
				17,
				amber if j == s.selected else ink
			)
			label(190, y, "%02d / %03d" % [s.ammo[j], s.stock[j]])
			bar(290, y - 10, s.heat[j] / 100., 85)
		label(
			16,
			201,
			(
				"%.1f s    %d °C     %04d m    %s"
				% [
					s.reload_time[s.selected],
					s.heat[s.selected] + 23,
					s.range_m,
					"ARM" if s.active(1208) else "SAFE"
				]
			)
		)
		label(
			16,
			234,
			s.fire_error(s.selected) if s.fire_error(s.selected) else "BESLEME   /   HAZIR",
			18,
			amber
		)
		label(16, 267, "01       02       03       04       YÜKLE", 15)
