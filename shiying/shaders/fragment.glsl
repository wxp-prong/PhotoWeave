#version 330
 uniform sampler2DArray tiles;
 uniform sampler2D big,first;
 uniform vec2 resolution;
 uniform float t,grid,amount,detail;
 uniform vec2 focus;
 in vec2 uv,world;
 flat in vec3 a,b;
 flat in float layer,light;
 out vec4 f;
 void main(){
  vec2 screen=gl_FragCoord.xy/resolution-.5;
  vec3 photo=layer<0.?texture(first,uv).rgb:texture(tiles,vec3(uv,layer)).rgb;
  vec3 mosaic=clamp(b+(photo-a)*detail,0.,1.);
  float k=smoothstep(4.8,7.35,t-.7*length(world-(.5+focus)));
  vec3 color=mix(photo,mosaic,k);
  color=mix(color,texture(big,world).rgb,smoothstep(10.82,12.38,t));
  float vign=smoothstep(.6,3.,t)*(1.-smoothstep(9.,11.9,t));
  color*=light*(1.-vign*.97*dot(screen,screen));
  f=vec4(color,1.);
 }
