shader_type spatial;
varying vec2 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
float grain(vec2 q){
	vec2 a=floor(q);
	vec2 b=smoothstep(vec2(0.),vec2(1.),fract(q));
	vec4 h=fract(sin(dot(a,vec2(12.98,78.23))+vec4(0.,12.98,78.23,91.21))*4375.5);
	return mix(mix(h.x,h.y,b.x),mix(h.z,h.w,b.x),b.y);
}
void fragment(){
	float d=length(fwidth(p));
	vec2 tile=abs(mod(p+3.,6.)-3.);
	float seam=1.-smoothstep(.008,.018+d,min(tile.x,tile.y));
	float wear=grain(p*1.8)*.023+grain(p*.17)*.045+grain(p*39.)*.047/(1.+d*35.);
	vec3 cement=vec3(.26,.253,.234)+wear-.07*seam/(1.+d*11.);
	float lane=1.-smoothstep(.07,.08+d,abs(abs(p.x)-7.));
	float tick=1.-smoothstep(.06,.08+d,abs(mod(p.y+5.,10.)-5.));
	float paint=max(lane,tick*step(5.6,abs(p.x))*step(abs(p.x),7.));
	ALBEDO=mix(cement,vec3(.82,.59,.19),paint*grain(p*4.)/(1.+d));
	ROUGHNESS=.92;
}
