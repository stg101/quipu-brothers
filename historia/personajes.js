/* Personajes: ilustraciones vectoriales originales. No existen retratos de estas personas; son interpretaciones.
   Cada función devuelve un SVG de 700 x 900 (figura de medio cuerpo), iluminado por un fuego a la izquierda. */
"use strict";
const PERSONAJES=(()=>{
const P=(pts,f,x="")=>`<polygon points="${pts.map(p=>p.join(",")).join(" ")}" fill="${f}" ${x}/>`;
const R=(d,f,x="")=>`<path d="${d}" fill="${f}" ${x}/>`;
const L=(d,c,w,x="")=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const cab=x=>`<g transform="translate(0 46)">${x}</g>`;
const M=pts=>pts.map(([x,y])=>[700-x,y]);
const PIEL={cobre:["#e0a06a","#c17f4e","#8f5636","#5c3325","#3b2019"],oscura:["#c98a5b","#a66c43","#764730","#4a2a20","#2f1a15"],clara:["#f0c9a4","#d8a47c","#a8744f","#6b4433","#432a22"],noche:["#b3744c","#8d5738","#5f3a29","#3a231b","#241510"]};
const AZ="#5d78c9";
/* --- tejido: cuadrícula de motivos geométricos generada por semilla --- */
function rng(s){return()=>{s=(s*16807)%2147483647;return(s-1)/2147483646}}
function motivo(x,y,t,k,[a,b,c]){
  const s=t/6,q=(i,j,w,h,f)=>`<rect x="${x+i*s}" y="${y+j*s}" width="${w*s}" height="${h*s}" fill="${f}"/>`;
  let o=q(0,0,6,6,a);
  if(k===0)o+=q(1,1,4,4,b)+q(2,2,2,2,c);
  else if(k===1)o+=q(0,0,2,2,b)+q(2,2,2,2,b)+q(4,4,2,2,b)+q(4,0,2,2,c)+q(0,4,2,2,c);
  else if(k===2)o+=P([[x+t/2,y+s*.6],[x+t-s*.6,y+t/2],[x+t/2,y+t-s*.6],[x+s*.6,y+t/2]],b)+q(2,2,2,2,c);
  else if(k===3)o+=q(0,0,1,6,b)+q(1,1,1,5,b)+q(2,2,1,4,b)+q(3,3,1,3,b)+q(4,4,1,2,b)+q(4,1,1,1,c);
  else if(k===4)o+=q(1,1,4,1,b)+q(1,1,1,4,b)+q(1,4,3,1,b)+q(4,3,1,2,b)+q(3,3,1,1,c);
  else o+=q(0,1,6,1,b)+q(0,4,6,1,b)+q(2,2,2,2,c);
  return o;
}
function tela(id,cols,fil,t,pal,sem,ox=0,oy=0){
  const r=rng(sem);let o="";
  for(let j=0;j<fil;j++)for(let i=0;i<cols;i++){const k=Math.floor(r()*6),p=pal[Math.floor(r()*pal.length)];o+=motivo(ox+i*t,oy+j*t,t-1.5,k,p)}
  return`<clipPath id="${id}c"><use href="#${id}f"/></clipPath><g clip-path="url(#${id}c)">${o}</g>`;
}
/* --- rostro facetado --- */
function rostro({piel="cobre",viejo=0,ojos=1,boca="seria",mira=0,ancho=1,barba="",cejas="#1a1216",dy=0,ceno=0}={}){
  const[a,b,c,d,e]=PIEL[piel],W=p=>p.map(([x,y])=>[350+(x-350)*ancho,y+dy]),o=[];
  const pol=(p,f)=>o.push(P(W(p),f,`stroke="${f}" stroke-width=".8"`));
  pol([[350,240],[262,270],[244,340],[256,424],[270,486],[300,545],[350,572],[400,545],[430,486],[444,424],[456,340],[438,270]],c);
  pol([[350,452],[386,440],[400,470],[392,497],[350,500]],d);pol([[350,452],[314,440],[300,470],[308,497],[350,500]],b);
  /* cuello */
  pol([[292,520],[350,560],[350,612],[284,596]],c);pol([[350,560],[408,520],[416,596],[350,612]],d);pol([[292,520],[350,575],[408,520],[350,600]],e);
  /* lado iluminado */
  pol([[350,222],[278,232],[242,300],[240,338],[300,334],[350,330]],a);
  pol([[242,300],[234,352],[252,420],[270,396],[262,350],[240,338]],b);
  pol([[240,338],[300,334],[338,338],[334,372],[290,384],[262,368]],c);
  pol([[262,368],[290,384],[326,380],[318,440],[282,452],[252,420]],a);
  pol([[252,420],[282,452],[284,500],[264,480]],b);
  pol([[282,452],[318,440],[328,470],[306,492],[284,500]],b);
  pol([[284,500],[306,492],[350,498],[350,522],[308,536]],b);
  pol([[264,480],[284,500],[308,536],[322,566],[296,540]],c);
  pol([[308,536],[350,522],[350,574],[322,566]],a);
  /* lado en sombra */
  pol(M([[350,222],[278,232],[242,300],[240,338],[300,334],[350,330]]),c);
  pol(M([[242,300],[234,352],[252,420],[270,396],[262,350],[240,338]]),e);
  pol(M([[240,338],[300,334],[338,338],[334,372],[290,384],[262,368]]),e);
  pol(M([[262,368],[290,384],[326,380],[318,440],[282,452],[252,420]]),d);
  pol(M([[252,420],[282,452],[284,500],[264,480]]),e);
  pol(M([[282,452],[318,440],[328,470],[306,492],[284,500]]),d);
  pol(M([[284,500],[306,492],[350,498],[350,522],[308,536]]),d);
  pol(M([[264,480],[284,500],[308,536],[322,566],[296,540]]),e);
  pol(M([[308,536],[350,522],[350,574],[322,566]]),c);
  /* nariz */
  pol([[350,318],[336,336],[326,400],[314,440],[350,452]],a);pol([[350,318],[364,336],[374,400],[386,440],[350,452]],d);
  pol([[314,440],[350,452],[386,440],[372,456],[350,462],[328,456]],e);pol([[346,326],[350,318],[356,330],[358,436],[350,446],[344,430]],b);
  /* ojos */
  const oj=(x,lado)=>{const y=357+dy,s=lado?1:-1,X=350+(x-350)*ancho;if(!ojos)return L(`M${X-25} ${y}Q${X} ${y+11} ${X+25} ${y-1}`,e,4.5);
    return P([[X-27,y+2],[X-8,y-10],[X+14,y-9],[X+27,y+1],[X+8,y+9],[X-12,y+9]],lado?"#b9a893":"#f2e4cf")+`<g class="pupila"><circle cx="${X+mira*7}" cy="${y-1}" r="9.2" fill="#1b0f0d"/><circle cx="${X+mira*7-3}" cy="${y-4}" r="2.4" fill="${lado?"#8ea4e6":"#ffd79a"}"/></g>`+L(`M${X-29} ${y+2}L${X-8} ${y-12}L${X+15} ${y-11}L${X+29} ${y+1}`,"#160c0b",5)};
  o.push(oj(292,0),oj(408,1));
  o.push(L(`M${350+(252-350)*ancho} ${336+dy}L${350+(284-350)*ancho} ${322+dy-ceno*2}L${350+(328-350)*ancho} ${332+dy+ceno*8}`,cejas,10),L(`M${350+(448-350)*ancho} ${336+dy}L${350+(416-350)*ancho} ${322+dy-ceno*2}L${350+(372-350)*ancho} ${332+dy+ceno*8}`,cejas,10));
  /* boca */
  const by=492+dy;
  if(boca==="habla")o.push(P([[312,by-2],[338,by-11],[350,by-7],[362,by-11],[388,by-2],[368,by+20],[332,by+20]],"#2a0f10"),P([[318,by-3],[338,by-12],[350,by-8],[362,by-12],[382,by-3],[350,by+2]],d),P([[326,by+14],[374,by+14],[362,by+26],[338,by+26]],c));
  else{const k=boca==="triste"?7:boca==="firme"?-1:2;o.push(P([[312,by+k],[338,by-9],[350,by-5],[362,by-9],[388,by+k],[350,by+3]],d),P([[314,by+k],[350,by+3],[386,by+k],[364,by+15],[336,by+15]],c),L(`M308 ${by+k+1}L350 ${by+3}L392 ${by+k+1}`,e,4))}
  if(viejo){const w=(p,k)=>o.push(L(p,k,3,'opacity=".75"'));w(`M262 ${392+dy}l26 12M258 ${402+dy}l22 16`,d);w(`M438 ${392+dy}l-26 12M442 ${402+dy}l-22 16`,e);w(`M300 ${446+dy}Q288 ${476+dy} 298 ${506+dy}`,d);w(`M400 ${446+dy}Q412 ${476+dy} 402 ${506+dy}`,e);w(`M282 ${276+dy}Q350 ${264+dy} 418 ${276+dy}M290 ${296+dy}Q350 ${286+dy} 410 ${296+dy}`,c)}
  if(barba){const[b1,b2,b3]=barba;o.push(P([[256,440],[284,462],[304,470],[350,462],[396,470],[416,462],[444,440],[436,520],[404,580],[350,640],[296,580],[264,520]].map(([x,y])=>[x,y+dy]),b2),P([[256,440],[284,462],[304,470],[350,462],[350,640],[296,580],[264,520]].map(([x,y])=>[x,y+dy]),b1),P([[310,486],[350,478],[390,486],[368,500],[332,500]].map(([x,y])=>[x,y+dy]),"#3a1515"),P([[300,480],[350,458],[400,480],[350,474]].map(([x,y])=>[x,y+dy]),b3))}
  /* luz fría de contorno */
  o.push(L(`M${350+(458-350)*ancho} ${300+dy}L${350+(466-350)*ancho} ${352+dy}L${350+(448-350)*ancho} ${420+dy}L${350+(436-350)*ancho} ${480+dy}L${350+(404-350)*ancho} ${540+dy}`,AZ,4,'opacity=".75"'));
  return`<g class="rostro" transform="translate(0 46)">${o.join("")}</g>`;
}
/* --- pelo, tocados --- */
function pelo({col="#17101a",luz="#3b2c3a",corto=0,cana=0,dy=0}={}){
  const c=cana?"#8d8792":col,l=cana?"#cfc6c4":luz,f=corto?470:560;
  const G=x=>`<g transform="translate(0 46)">${x}</g>`;
  return{atras:G(P([[350,178],[270,190],[218,250],[206,360],[214,f],[262,f+16],[300,420],[400,420],[438,f+16],[486,f],[494,360],[482,250],[430,190]].map(([x,y])=>[x,y+dy]),c)),
    delante:G(P([[350,186],[282,200],[236,250],[226,330],[246,322],[262,290],[300,282],[350,286]].map(([x,y])=>[x,y+dy]),c)+P(M([[350,186],[282,200],[236,250],[226,330],[246,322],[262,290],[300,282],[350,286]]).map(([x,y])=>[x,y+dy]),cana?"#5f5a68":"#0e0912")+L(`M264 ${216+dy}Q238 ${250+dy} 232 ${306+dy}M290 ${204+dy}Q262 ${232+dy} 254 ${280+dy}`,l,4,'opacity=".8"')+L(`M226 ${330+dy}L216 ${f+dy}M240 ${340+dy}L232 ${f+dy}`,l,3,'opacity=".45"')+L(`M484 ${270+dy}L492 ${360+dy}L484 ${f+dy}`,AZ,4,'opacity=".6"'))};
}
const llauto=(c1,c2,pl="",dy=0)=>{let s=R(`M226 ${262+dy}Q350 ${214+dy} 474 ${262+dy}L476 ${296+dy}Q350 ${246+dy} 224 ${296+dy}Z`,c1);for(let i=0;i<8;i++){const x=238+i*29,y=265+dy-Math.sin((i+.5)/8*Math.PI)*22;s+=P([[x,y+4],[x+12,y+1],[x+16,y+24],[x+4,y+27]],c2)}
  return cab(s+(pl?R(`M350 ${236+dy}Q330 ${170+dy} 340 ${96+dy}Q372 ${150+dy} 366 ${236+dy}Z`,pl)+L(`M353 ${232+dy}L346 ${120+dy}`,"#fff7",3):""))};
/* --- cuerpos --- */
function unku(id,pal,sem,{base="#7c1d33",som="#4c1024",banda=1}={}){
  const f="M350 628L262 640Q170 664 118 742L70 900H630L582 742Q530 664 438 640Z";
  return`<defs><path id="${id}f" d="${f}"/></defs><use href="#${id}f" fill="${base}"/>`+(banda?tela(id,16,3,44,pal,sem,-2,744):"")+tela(id+"p",0,0,1,pal,1)+R("M350 628L438 640Q530 664 582 742L630 900H350Z","#0a0c22",'opacity=".42"')+R("M350 628L300 634L350 716L400 634Z","#1c0d14")+L("M300 634L350 716L400 634","#e7b04a",7)+L("M118 742Q170 664 262 640",som,0)+L("M582 742Q530 664 438 640",AZ,4,'opacity=".7"')+L("M118 742Q170 664 262 640","#ffd08a",4,'opacity=".55"');
}
const manto=(c,d)=>R("M262 632Q150 662 96 760L52 900H236L262 720Z",c)+R("M438 632Q550 662 604 760L648 900H470L440 720Z",d)+L("M262 634Q238 760 232 900","#ffd08a",5,'opacity=".5"');
/* mano facetada: origen en la muñeca, apunta hacia arriba */
const mano=(x,y,r,esc,piel,puno=0)=>{const[a,b,c,d]=PIEL[piel];return`<g transform="translate(${x} ${y}) rotate(${r}) scale(${esc})">`+P([[-26,10],[-30,-40],[-22,-66],[28,-66],[32,-36],[26,10]],b)+P([[4,10],[6,-66],[28,-66],[32,-36],[26,10]],c)+
  (puno?P([[-30,-40],[-34,-80],[-18,-96],[26,-96],[36,-74],[32,-40]],b)+L("M-18 -94L-16 -58M-2 -97L0 -60M14 -96L16 -60",d,4)+P([[-34,-58],[-40,-40],[8,-34],[14,-50]],a):
  P([[-22,-62],[-26,-118],[-14,-122],[-8,-64]],a)+P([[-8,-64],[-10,-134],[2,-136],[6,-64]],a)+P([[6,-64],[6,-130],[17,-130],[18,-64]],b)+P([[18,-62],[22,-112],[32,-110],[29,-58]],c)+P([[-28,-36],[-52,-70],[-42,-82],[-20,-54]],a))+`</g>`};
const manga=(x1,y1,x2,y2,w,c,d)=>{const an=Math.atan2(y2-y1,x2-x1)+Math.PI/2,ux=Math.cos(an)*w,uy=Math.sin(an)*w;return P([[x1+ux,y1+uy],[x2+ux*.6,y2+uy*.6],[x2-ux*.6,y2-uy*.6],[x1-ux,y1-uy]],c)+P([[x1,y1],[x2,y2],[x2-ux*.6,y2-uy*.6],[x1-ux,y1-uy]],d)};
/* quipu colgado entre dos puntos */
function quipu(x1,y1,x2,y2,{n=15,lar=230,cae=46,cols=["#efe8d8","#e7b04a","#f0546f","#b08a62"],sem=5,roto=0}={}){
  const r=rng(sem);let o="";
  for(let i=0;i<n;i++){const u=(i+.6)/(n+.2);if(roto&&r()<roto)continue;const x=x1+(x2-x1)*u,y=y1+(y2-y1)*u+Math.sin(u*Math.PI)*cae,l=lar*(.62+r()*.38)*(roto?.4+r()*.6:1),c=cols[Math.floor(r()*cols.length)],sw=(r()-.5)*16;
    o+=`<g class="hebra" style="animation-delay:${-(i*.23).toFixed(2)}s;transform-origin:${x}px ${y}px">`+L(`M${x} ${y}q${sw*.3} ${l*.5} ${sw} ${l}`,c,4.6);const nk=1+Math.floor(r()*4);
    for(let k=0;k<nk;k++){const v=.16+k*.2+r()*.06,xx=x+sw*v*v+sw*.15*v,yy=y+l*v,g=1+Math.floor(r()*4);for(let h=0;h<g;h++)o+=`<ellipse cx="${xx}" cy="${yy+h*7.5}" rx="6.4" ry="4.2" fill="${c}" transform="rotate(14 ${xx} ${yy+h*7.5})"/>`}o+="</g>"}
  return o+L(`M${x1} ${y1}Q${(x1+x2)/2} ${(y1+y2)/2+cae*2} ${x2} ${y2}`,"#8a6644",13)+L(`M${x1} ${y1}Q${(x1+x2)/2} ${(y1+y2)/2+cae*2} ${x2} ${y2}`,"#cfa576",5,'stroke-dasharray="5 8"');
}
const svg=(id,t,c)=>`<svg class="personaje" data-p="${id}" viewBox="0 0 700 900" role="img" aria-label="${t}" xmlns="http://www.w3.org/2000/svg">${c}</svg>`;
const rojo=[["#7c1d33","#e7b04a","#efe8d8"],["#1f2f63","#efe8d8","#f0546f"],["#e7b04a","#7c1d33","#1f2f63"],["#2b1420","#f0546f","#e7b04a"]];
const azul=[["#1f3a6e","#efe8d8","#e7b04a"],["#15264d","#7fa3d8","#efe8d8"],["#e7b04a","#15264d","#f0546f"]];
const tierra=[["#5b3a2a","#e2c79b","#b4552f"],["#3a251c","#b4552f","#e7b04a"],["#8a6a45","#3a251c","#efe8d8"]];
const verde=[["#2f4f3f","#efe8d8","#e7b04a"],["#1d352c","#b4552f","#e2c79b"],["#e7b04a","#1d352c","#b4552f"]];
return{
 camayo(){const h=pelo();return svg("camayo","El quipucamayoc, encargado de los quipus",h.atras+unku("k",tierra,41,{base:"#5b2f26",som:"#2f1712"})+rostro({piel:"oscura",viejo:1,ojos:1,boca:"firme",ancho:.97})+h.delante+llauto("#b4552f","#e7b04a")+
   quipu(96,596,604,596,{n:19,lar:250,cae:70,sem:17})+manga(126,812,112,690,46,"#5b2f26","#3b1d17")+manga(574,812,588,690,46,"#3b1d17","#24110d")+mano(100,694,8,.86,"oscura",1)+mano(600,694,-8,.86,"oscura",1))},
 huaura(){const h=pelo({cana:1,corto:1});return svg("huaura","Don Diego, jefe en Huaura, 1549",h.atras+manto("#22345f","#141f3d")+unku("h",azul,23,{base:"#24406f",som:"#14264a"})+rostro({piel:"oscura",viejo:1,boca:"triste",mira:-.3,ceno:-1,ancho:.96})+h.delante+cab(R("M222 280Q230 168 350 160Q470 168 478 280Q350 236 222 280Z","#e2c79b")+R("M350 160Q470 168 478 280Q414 254 350 251Z","#a88a5f")+L("M236 232Q350 190 464 232M228 262Q350 218 472 262","#b4552f",8))+
   quipu(214,800,486,800,{n:9,lar:130,cae:26,sem:9,roto:.35})+mano(196,842,20,.8,"oscura",1)+mano(504,842,-20,.8,"oscura",1))},
 paucar(){const h=pelo();return svg("paucar","Paucar Guaman, jefe de los chupachu, 1549",h.atras+manto("#3c1a4a","#241032")+unku("p",rojo,77)+rostro({piel:"cobre",boca:"habla",mira:.35,ceno:.6})+h.delante+llauto("#7c1d33","#e7b04a","#e7b04a")+cab(`<circle cx="226" cy="430" r="23" fill="#e7b04a"/><circle cx="226" cy="430" r="11" fill="#8d6320"/><circle cx="474" cy="430" r="23" fill="#9c6f25"/><circle cx="474" cy="430" r="11" fill="#5a3f14"/>`)+
   manga(560,812,520,716,44,"#4c1024","#2c0a16")+mano(514,720,14,.92,"cobre"))},
 interprete(){const h=pelo({corto:1});return svg("interprete","Diego, intérprete indígena, 1549",h.atras+R("M350 628L262 640Q170 664 118 742L70 900H630L582 742Q530 664 438 640Z","#2c3a44")+R("M350 628L438 640Q530 664 582 742L630 900H350Z","#1a242c")+P([[300,628],[350,700],[400,628],[418,668],[350,742],[282,668]],"#e9dcc2")+P([[350,700],[400,628],[418,668],[350,742]],"#a99a82")+L("M350 742L350 900","#0f151a",5)+L("M582 742Q530 664 438 640",AZ,4,'opacity=".7"')+rostro({piel:"cobre",boca:"habla",mira:.8,ancho:.94})+h.delante)},
 visitador(){return svg("visitador","El visitador español, 1549",R("M350 632L250 646Q150 676 100 760L60 900H640L600 760Q550 676 450 646Z","#16131f")+R("M350 632L450 646Q550 676 600 760L640 900H350Z","#0a0912")+L("M350 690V900","#3a3347",6)+[740,800,860].map(y=>`<circle cx="350" cy="${y}" r="7" fill="#c9a24a"/>`).join("")+rostro({piel:"clara",boca:"firme",barba:["#6b3c22","#42230f","#8d5530"],ceno:1,mira:.4,cejas:"#3d2112"})+
   P([[258,590],[300,612],[350,624],[400,612],[442,590],[452,626],[400,660],[350,668],[300,660],[248,626]],"#efe8d8")+P([[350,624],[400,612],[442,590],[452,626],[400,660],[350,668]],"#a9a3a0")+[272,296,322,350,378,404,428].map(x=>L(`M${x} 618L${x+(x-350)*.07} 650`,"#8f8a8c",3)).join("")+
   cab(R("M150 262Q350 190 550 262Q470 296 350 290Q230 296 150 262Z","#0b0a12")+R("M238 262Q226 120 350 112Q474 120 462 262Q350 226 238 262Z","#1b1826")+R("M350 112Q474 120 462 262Q408 246 350 243Z","#0f0d18")+L("M238 250Q350 212 462 250","#7c1d33",12)+L("M150 262Q250 224 350 224","#ffd08a",4,'opacity=".5"')+R("M446 236Q540 150 590 180Q560 250 452 250Z","#efe8d8",'opacity=".92"')+L("M452 246Q530 190 580 184","#a9a3a0",3))+
   P([[96,846],[300,800],[338,900],[90,900]],"#efe2c4")+P([[96,846],[300,800],[306,816],[104,864]],"#cdb98f")+L("M140 868L270 838M150 886L290 854","#6b4a2c",3)+manga(140,790,232,846,40,"#16131f","#0a0912")+mano(240,862,118,.62,"clara",1)+L("M262 866Q330 770 396 740","#efe8d8",6)+R("M396 740Q352 742 322 790Q360 786 396 740Z","#efe8d8"))},
 xulca(){const h=pelo();return svg("xulca","Cristóbal Xulca Cóndor, jefe de los quero, 1562",h.atras+unku("x",verde,131,{base:"#2f4f3f",som:"#1d352c"})+rostro({piel:"oscura",boca:"habla",mira:.6,ancho:1.02,ceno:.3})+h.delante+llauto("#2f4f3f","#e2c79b")+manga(566,812,548,700,44,"#1d352c","#10221b")+mano(546,706,8,.96,"oscura"))},
 xagua(){const h=pelo({cana:1});return svg("xagua","Diego Xagua, gobernador de los chupachu, 1562",h.atras+manto("#6d1a30","#3d0d1c")+unku("a",rojo,301,{base:"#202c5c",som:"#141c3d"})+rostro({piel:"cobre",viejo:1,boca:"firme",mira:.2,ceno:.5})+h.delante+llauto("#202c5c","#f0546f")+cab(`<circle cx="224" cy="432" r="27" fill="#e7b04a"/><circle cx="224" cy="432" r="13" fill="#8d6320"/><circle cx="476" cy="432" r="27" fill="#9c6f25"/><circle cx="476" cy="432" r="13" fill="#5a3f14"/>`)+
   quipu(300,690,566,690,{n:10,lar:170,cae:34,sem:33})+mano(290,740,14,.8,"cobre",1)+mano(574,740,-14,.8,"cobre",1))},
 kollana(){const h=pelo();return svg("kollana","Oficial de una mitad de Chucuito",h.atras+unku("q",azul,9,{base:"#1f3a6e",som:"#15264d"})+rostro({piel:"noche",boca:"seria",mira:.5,ancho:1.03})+h.delante+cab(R("M232 268Q250 90 350 84Q450 90 468 268Q350 226 232 268Z","#7c1d33")+R("M350 84Q450 90 468 268Q410 244 350 240Z","#4c1024")+L("M236 244Q350 204 464 244M244 206Q350 170 456 206M256 168Q350 136 444 168","#e7b04a",7))+quipu(150,740,550,740,{n:12,lar:140,cae:44,sem:50})+mano(140,786,12,.8,"noche",1)+mano(560,786,-12,.8,"noche",1))},
 anciana(){const h=pelo({cana:1});return svg("anciana","Poco, anciana de Canchapara, 1562",h.atras+manto("#6b3a22","#3c1f12")+R("M350 628L262 640Q170 664 118 742L70 900H630L582 742Q530 664 438 640Z","#4b2a3f")+R("M350 628L438 640Q530 664 582 742L630 900H350Z","#2a1624")+L("M244 660L456 800","#e7b04a",10)+`<circle cx="350" cy="700" r="24" fill="#c9a24a"/><circle cx="350" cy="700" r="12" fill="#7a5a22"/>`+L("M350 720L420 860","#c9a24a",6)+rostro({piel:"oscura",viejo:1,boca:"seria",mira:.8,ancho:.95})+h.delante+cab(R("M214 420Q196 180 350 168Q504 180 486 420Q470 250 350 236Q230 250 214 420Z","#8a4a2c")+R("M350 168Q504 180 486 420Q470 250 350 236Z","#54291a")+L("M232 300Q250 220 350 208Q450 220 468 300","#e2c79b",6)))}
};
})();
if(typeof module!=="undefined")module.exports=PERSONAJES;
