#version 330
 in vec2 src,dst;
 in float id;
 in vec3 avg,goal;
 in vec4 r;
 uniform float t,grid,amount,detail;
 uniform vec2 focus;
 out vec2 uv,world;
 flat out vec3 a,b;
 flat out float layer,light;

 void main(){
  vec2 q=vec2(gl_VertexID%2,gl_VertexID/2)-.5;
  uv=q+.5;
  layer=length(src)<.1?-1.:id;
  a=avg;b=goal;
  // All exports use the same time base, independent of frame rate.
  float u=clamp((t-.16)/12.28,0.,1.);
  float progress=1.-pow(1.-u,2.24);
  float zoom=exp(log(grid)*progress*smoothstep(-.44,1.05,t));
  float row=src.y;
  float side=sign(src.x-dst.x);
  // Finish the foreground before filling the background.
  float face=length(((dst-focus*grid)*85./grid)/vec2(18.8,47.));
  float bg=smoothstep(1.0,1.045,face+.048*(r.w-.5));
  float delay=.62*min(1.,face)+.24*sin(.35*row)+.22*r.x+.78*bg;
  float m=smoothstep(4.88,8.64,t-delay);
  float flight=sin(3.14159265*m);
  float lock=smoothstep(7.8,10.8,t);
  float gap=1.-.051*smoothstep(.16,1.,t)*(1.-lock)-.115*flight;
  vec2 center=mix(src,dst,m);
  center.x+=side*flight*(.55*sin(row*1.55)+.65*(r.y-.5));
  center.y+=flight*(0.85*sin(.14*dst.x+.07*row)+.26*(r.z-.5));
  float wings=smoothstep(5.55,7.75,t)*(1.-smoothstep(8.05,10.32,t-.42*r.w));
  center.x+=bg*sign(dst.x-focus.x*grid)*amount*grid/85.*wings*(8.+2.*sin(row*.51)+2.1*r.y);
  vec2 d=q*gap;
  world=(dst+d)/grid+.5;
  vec2 pos=(center+d)/zoom;
  gl_Position=vec4(pos*2.,.15*flight+.04*r.z,1.);
  light=1.-bg*wings*.53-flight*.06;
 }
