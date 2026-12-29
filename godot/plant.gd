extends RefCounted

# V5 indices are stamped by prepare_game.py before import.
const CIRCUITS = [
	"Yardımcı güç",
	"Pompa I",
	"Pompa II",
	"Ana bara",
	"Hidrolik",
	"Havalandırma",
	"Sensörler",
	"Bilgisayar",
	"Bacak hattı",
	"Kol hattı",
	"Denge hattı",
	"Kokpit",
	"Optik",
	"Besleme",
	"Telsiz",
	"İç ışık",
	"Far",
	"Silecek",
	"Eşanjör",
	"Silah fanı",
	"Harita"
]
const NAMES = {
	3431: "E-01 servis kapağı",
	3432: "E-03 servis kapağı",
	3433: "Takım çekmecesi",
	3434: "Yedek çekmecesi",
	1395: "Sis perdesi",
	1404: "Silah soğutma",
	1409: "Besleme",
	1418: "Yedek besleme",
	91: "Sol cam tahliye",
	92: "Sağ cam tahliye",
	940: "Yedek göstergeler",
	123: "Test",
	2: "Asansörü indir",
	3: "Acil durdur",
	11: "Asansörü kaldır",
	12: "Asansörü çağır",
	1013: "Arka kapı",
	1016: "Arka kapı",
	1017: "Acil tahliye",
	1096: "Üst kapak",
	967: "Ana batarya",
	1091: "Yardımcı güç",
	1010: "Kumanda devri",
	1094: "Ön kontrol",
	1071: "Çekirdek başlat",
	1048: "İzolasyon",
	966: "Acil kesme",
	1044: "Giriş vanası",
	1045: "Dönüş vanası",
	227: "Emniyet kemeri",
	529: "Silah ekranı",
	558: "Sistem ekranı",
	115: "Kokpit gücü",
	1496: "Denge kalibrasyonu",
	843: "Dış kamera",
	1568: "Park freni",
	1514: "Hareket izni",
	1208: "Ateş izni",
	1217: "Emniyet kapağı",
	339: "Ekranları başlat",
	3400: "Merdiven",
	3401: "Pilot koltuğu",
	3402: "Yangın söndür",
	3403: "Kontrol listesi",
	3404: "Bakım feneri",
	3405: "Duruş",
	3406: "Hedef",
	3407: "Kamera",
	3408: "Gece",
	3409: "Termal",
	3410: "Şarjör",
	3411: "Projektör",
	3412: "Telsiz testi",
	3413: "Koltuk yüksekliği",
	3414: "Acil durdur",
	3415: "Acil durdur",
	3416: "Köprü barası"
}
var on = {1568: true, 529: true, 558: true, 1409: true, 940: true}
var values = {
	1044: 1.0,
	1045: 1.0,
	118: 0.6,
	114: 0.7,
	116: 0.6,
	384: 0.75,
	332: 0.5,
	1573: 0.5,
	1588: 0.6,
	1613: 0.7,
	25: 0.6,
	26: 0.6,
	39: 0.0,
	40: 0.0,
	37: 0.5,
	38: 0.5,
	3413: 0.5
}
var battery = 94.0
var reserve = 100.0
var volts = 0.0
var amps = 0.0
var flow = 0.0
var temp = 23.0
var pressure = 0.0
var charge = 1.0
var rpm = 0.0
var output = 0.0
var check = 0.0
var boot = 0.0
var calibration = 0.0
var load_ratio = 0.0
var bottles = 2
var fault = ""
var lift = 0.0
var door = 0.0
var hatch = 0.0
var locked = true
var stance = 0.0
var seated = false
var speed = 0.0
var turning = 0.0
var selected = 0
var ammo = [8, 90, 6, 6]
var stock = [32, 450, 12, 12]
var heat = [0., 0., 0., 0.]
var cooldown = [0., 0., 0., 0.]
var reload_time = [0., 0., 0., 0.]
var channel = 1
var zoom = 1.0
var camera = 0
var mode = 0
var pages = [0, 0, 0]
var damage = [0., 0., 0., 0.]
var range_m = 0.0
var heading = 0.0
var pos = Vector3.ZERO
var target = Vector3.ZERO
var tracking = false
var braced = false
var clock = 0.0
var smoke = 3
var smoke_time = 0.
var burst = 0
var release_time = 0.
var fire_group = 0
var test_time = 0.
var radio_band = 0
var radio_channels = [1, 1]
var radio_volume = .6
var hydraulic_leak = 0.
const WEAPONS = ["AĞIR TOP", "DÖNER TOP", "SOL POD", "SAĞ POD"]
const ALIAS = {
	99: 967,
	97: 968,
	113: 971,
	117: 972,
	1708: 972,
	121: 1010,
	122: 982,
	102: 843,
	846: 3411,
	1694: 983,
	1682: 985,
	1687: 1048,
	1307: 966,
	1271: 3407,
	1274: 3406,
	1282: 3405,
	1640: 3412,
	1643: 1496,
	1651: 3405,
	1537: 1568,
	1425: 3410,
	1276: 3420,
	1644: 1573,
	119: 119
}


func key(i):
	if i >= 103 and i <= 112:
		return [979, 980, 981, 982, 983, 984, 985, 986, 987, 988][i - 103]
	if i in range(439, 450, 2):
		return 974 + (i - 439) / 2
	if i in range(499, 510, 2):
		return 980 + (i - 499) / 2
	if i in range(415, 430, 2):
		return [3407, 3408, 3409, 3406, 3410, 1409, 1404, 1395][(i - 415) / 2]
	if i in range(475, 490, 2):
		return [115, 339, 843, 1496, 1514, 1568, 983, 973][(i - 475) / 2]
	if i in [219, 221, 223, 280, 283]:
		return 227
	return ALIAS.get(i, i)


func name_for(i):
	if i >= 968 and i <= 988:
		return CIRCUITS[i - 968]
	return NAMES.get(i, "")


func active(i):
	return on.get(i, false)


func aux():
	return (active(967) and battery > 0 or active(100) and reserve > 0) and active(968)


func stable():
	return rpm >= 0.999 and active(1071) and aux()


func bus():
	return stable() and active(971)


func cockpit():
	return active(115) and active(979) and bus()


func display():
	return cockpit() and active(339) and boot >= 3.0


func optics():
	return display() and active(843) and active(980) and active(974)


func error_for(i):
	if i == 1008 and (active(1071) or rpm > 0.01 or not active(1048)):
		return "ÖNCE ÇEKİRDEĞİ İZOLE ET"
	if i == 968 and not (active(967) or active(100)):
		return "BATARYA AYRILMIŞ"
	if i in [1094, 1071, 971] and not aux():
		return "YARDIMCI GÜÇ YOK"
	if i in [1094, 1071]:
		if active(1048) or active(1008):
			return "KORUMA KAPAĞI / İZOLASYON"
		if flow < 30:
			return "SOĞUTMA AKIŞI YOK"
		if temp > 90:
			return "ÇEKİRDEK SICAK"
	if i == 1071 and check < 2:
		return "ÖN KONTROL YAP"
	if i == 971 and not stable():
		return "ÜRETİM KARARSIZ"
	if i in [1010, 115, 1514, 1208, 1496, 843, 339, 3405] and not bus():
		return "ANA BARA KAPALI"
	if i in [1010, 1514, 1496, 3405]:
		if not active(975):
			return "BİLGİSAYAR KAPALI"
		if not active(974):
			return "SENSÖR DEVRESİ KAPALI"
		if pressure < 100:
			return "HİDROLİK BASINÇ YETERSİZ"
	if i in [115, 1514, 1208, 3405, 1496, 339, 843]:
		if not seated:
			return "KOLTUĞA OTUR"
		if not active(1010):
			return "KUMANDA DEVRİ YAPILMADI"
		if not active(227):
			return "KEMER AÇIK"
		if not active(979):
			return "KOKPİT SİGORTASI AÇIK"
		if i != 115 and not cockpit():
			return "KOKPİT GÜCÜ YOK"
		if i not in [115, 339] and not display():
			return "EKRANLARI BAŞLAT"
	if i == 843 and not active(980):
		return "OPTİK SİGORTASI AÇIK"
	if i in [1496, 1514, 3405]:
		if not active(978):
			return "DENGE HATTI KAPALI"
		if not optics():
			return "DIŞ KAMERA KAPALI"
	if i in [1514, 3405]:
		if door > 0 or active(1013):
			return "ARKA KAPI AÇIK"
		if lift > 0 or not locked:
			return "ASANSÖR KİLİTLENMEDİ"
		if calibration < 2:
			return "DENGE KALİBRASYONU GEREKLİ"
		if not active(976):
			return "BACAK HATTI KAPALI"
	if i == 3405:
		if not active(1514):
			return "HAREKET İZNİ YOK"
		if active(1568):
			return "PARK FRENİ DEVREDE"
	return ""


func operate(i):
	if i == 1091:
		i = 968
	if i == 1395:
		if not bus():
			return "ANA BARA KAPALI"
		if smoke <= 0 or smoke_time > 0:
			return "SİS HAZIR DEĞİL"
		smoke -= 1
		smoke_time = 7
		on[1395] = true
		return "SİS   /   %d" % smoke
	if i == 123:
		test_time = 2
		return "LAMBA TESTİ"
	if i in [966, 3402, 3414, 3415]:
		if i == 3402:
			if bottles == 0:
				return "TÜP BOŞ"
			bottles -= 1
			temp = max(23, temp - 45)
		on[1048] = true
		on[1071] = false
		on[1514] = false
		on[1568] = true
		on[1208] = false
		return "ACİL KESME"
	if i == 227 and active(i) and (not active(1568) or speed > 0.02):
		return "ÖNCE PARK FRENİ"
	if i == 1568 and active(i) and not active(1514):
		return "HAREKET İZNİ YOK"
	if i == 1208 and not active(1217) and not active(i):
		return "EMNİYET KAPAĞI KAPALI"
	if i == 3410:
		if reload_time[selected] <= 0 and stock[selected] > 0:
			reload_time[selected] = 3
		return ""
	if i == 3407:
		camera = (camera + 1) % 3
		tracking = false
		return ""
	if i in [3408, 3409]:
		mode = 0 if mode == i - 3407 else i - 3407
		return ""
	if not active(i):
		var msg = error_for(i)
		if msg:
			return msg
	if i == 1048 and not active(i):
		on[1071] = false
	if i == 1094:
		check = 0
	if i == 1496:
		calibration = 0
	if i == 339:
		boot = 0
	on[i] = not active(i) if i not in [1094, 1496, 339] else true
	return ""


func tick(dt, motion):
	clock += dt
	test_time = max(0, test_time - dt)
	smoke_time = max(0, smoke_time - dt)
	if smoke_time == 0:
		on[1395] = false
	radio_volume = values[25 + radio_band]
	channel = radio_channels[radio_band]
	if active(1071) and temp > 94:
		hydraulic_leak = min(.5, hydraulic_leak + dt * .003)
		charge = max(.3, charge - hydraulic_leak * dt * .03)
	for j in 4:
		if heat[j] > 90:
			damage[j] = min(100, damage[j] + dt * 2)
	if active(3433) and not seated and not active(1071):
		hydraulic_leak = 0
		for j in 4:
			damage[j] = max(0, damage[j] - dt * 12)
	if active(3434) and not active(972):
		charge = min(1, charge + .15 * dt)
	for j in 4:
		cooldown[j] = max(0, cooldown[j] - dt)
		heat[j] = max(0, heat[j] - dt * (13 if active(1404) and active(987) and bus() else 3))
		if reload_time[j] > 0 and bus() and active(981) and (active(1409) or active(1418)):
			reload_time[j] = max(0, reload_time[j] - dt)
			if reload_time[j] == 0:
				var amount = min([8, 90, 6, 6][j] - ammo[j], stock[j])
				stock[j] -= amount
				ammo[j] += amount
	var pumps = int(active(969)) + int(active(970))
	flow = move_toward(flow, 60 * pumps * min(values[1044], values[1045]) if aux() else 0., dt * 32)
	if not aux() or active(1048):
		on[1071] = false
		on[1094] = false
	if active(1094):
		check = min(2, check + dt)
	else:
		check = 0
	rpm = move_toward(rpm, 1 if active(1071) else 0, dt / 9)
	if temp >= 110:
		fault = "AŞIRI ISI • ACİL KESME"
		on[1071] = false
		on[1048] = true
	elif temp < 80:
		fault = ""
	load_ratio = (
		0.09
		+ motion * 0.52
		+ int(active(972)) * .14
		+ int(active(973)) * .04
		+ int(cockpit()) * .07
		+ int(active(3411)) * .05
		+ int(active(1404)) * .03
	)
	amps = (
		(
			9
			+ 12 * pumps
			+ int(active(983)) * 4
			+ int(active(988)) * 2
			+ int(active(982)) * 3
			+ int(active(985)) * 2
			+ int(active(974)) * 5
			+ int(active(975)) * 4
			+ int(active(1071)) * 18
			+ (load_ratio * 210 if bus() else 0)
		)
		if aux()
		else 0.
	)
	output = lerp(output, rpm * (24 + amps * .78), min(1, dt * 1.6))
	if active(967):
		battery = clamp(battery + dt * (.06 if stable() else -amps * .00085), 0, 100)
	elif active(100):
		reserve = max(0, reserve - amps * dt * .002)
	volts = (
		27.8
		if stable()
		else (
			21 + battery * .04
			if active(967) and battery > 0
			else (22.0 if active(100) and reserve > 0 else 0.)
		)
	)
	temp = max(
		23,
		(
			temp
			+ (
				dt
				* (
					rpm * (2 + load_ratio * 6)
					- (temp - 23) * (.007 + flow * .0011 * (1 if active(986) else .22))
				)
			)
		)
	)
	var pump = bus() and active(972)
	pressure = move_toward(
		pressure, (205 - 48 * motion) * charge if pump else 0, dt * (32 if pump else 17)
	)
	if not bus() or not active(975) or not active(974):
		on[1010] = false
	if not cockpit() or not active(227) or not active(1010):
		on[339] = false
		on[1208] = false
		on[115] = false
	boot = min(3, boot + dt) if active(339) else 0.
	if not optics() or not active(978):
		on[1496] = false
	calibration = min(2, calibration + dt) if active(1496) else 0.
	if error_for(1514):
		on[1514] = false
		on[1568] = true
	stance = move_toward(stance, 1 if not error_for(3405) else 0, dt * .6)


func quick():
	battery = 94
	temp = 48
	charge = 1
	values[1044] = 1.
	values[1045] = 1.
	for i in range(967, 989):
		on[i] = true
	for i in [1071, 1094, 1010, 227, 115, 339, 843, 1496, 1514, 1404, 1217, 1208, 3411]:
		on[i] = true
	for i in [1048, 1008, 1568, 1013]:
		on[i] = false
	pressure = 205
	flow = 120
	rpm = 1
	boot = 3
	calibration = 2
	check = 2
	seated = true
	lift = 0
	door = 0
	locked = true
	stance = 1
	tick(.1, 0)


func warning():
	if fault:
		return fault
	if active(1071) and flow < 30:
		return "DÜŞÜK AKIŞ"
	return error_for(3405)


func fire_error(j):
	if not optics():
		return "OPTİK DEVRE DIŞI"
	if not active(1208):
		return "EMNİYETTE"
	if not active(977) or pressure < 100:
		return "KOL BASINCI DÜŞÜK"
	if damage[j] >= 90:
		return "BAKIM GEREKLİ"
	if not active(981) or not (active(1409) or active(1418)):
		return "BESLEME KESİK"
	if j == 0 and not braced:
		return "SPACE • SABİTLE"
	if heat[j] >= 90:
		return "AŞIRI ISI"
	if reload_time[j] > 0:
		return "YÜKLENİYOR"
	if ammo[j] <= 0:
		return "R • BESLE"
	return ""
