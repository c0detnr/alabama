shader_type canvas_item;
uniform int mode;
void fragment(){
	vec4 c=COLOR;
	float y=dot(c.rgb,vec3(.299,.587,.114));
	if(textureSize(TEXTURE,0).x==640 && mode==1){
		float grain=fract(sin(dot(UV+fract(TIME),vec2(12.9898,78.233)))*43758.545);
		c.rgb=vec3(.34,1.,.52)*(sqrt(y)*.91+grain*.08);
	}else if(textureSize(TEXTURE,0).x==640 && mode==2){
		float heat=smoothstep(.08,.88,1.-y);
		c.rgb=mix(vec3(.055,.035,.18),vec3(.88,.18,.04),heat);
		c.rgb=mix(c.rgb,vec3(1.,.95,.72),smoothstep(.68,.98,heat));
	}
	COLOR=c;
}
