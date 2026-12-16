"""Página do formigueiro em corte: estratos de terra, túneis, câmaras
do ninho e da comida, e as formigas-robô animadas pelos quadros da
simulação. Inline, sem CDN."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 958 — Enxames Robóticos (simulação)</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#f3e2c7;background:#2e1d10}
  .terra{max-width:1020px;margin:0 auto;padding:22px 18px 34px}
  header{text-align:center}
  header h1{margin:0;font-size:30px;letter-spacing:2px;text-transform:uppercase}
  header p{margin:6px 0 0;font-style:italic;color:#d9bd93}
  .aviso{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;background:#fff3cf;
    border:2px dashed #a8842c;border-radius:4px;padding:9px 12px;margin:16px 0;
    text-align:center;color:#5a4510}
  .palco{display:grid;grid-template-columns:1fr 280px;gap:20px;align-items:start}
  @media(max-width:820px){.palco{grid-template-columns:1fr}}
  .corte{border:6px solid #1d1208;border-radius:6px;box-shadow:0 16px 34px rgba(0,0,0,.5);
    background:#4a2f1b}
  .corte svg{display:block;width:100%;height:auto}
  .painel{background:#f7ecd4;color:#4a2f1b;border:1px solid #c9a86a;border-radius:6px;
    padding:16px 18px;box-shadow:0 10px 22px rgba(0,0,0,.4)}
  .painel h2{margin:0 0 10px;font-size:15px;letter-spacing:2px;text-transform:uppercase;color:#7a5228}
  .painel label{display:block;font-size:12.5px;letter-spacing:1px;text-transform:uppercase;
    color:#7a5c2e;margin-top:12px}
  .painel input[type=range]{width:100%;accent-color:#7a5228}
  .painel output{font-family:ui-monospace,monospace;font-size:13px}
  button{margin-top:16px;width:100%;background:#7a5228;color:#fdf3df;border:2px solid #54381a;
    border-radius:6px;font-family:Georgia,serif;font-size:16px;letter-spacing:1px;
    padding:10px;cursor:pointer}
  button:hover{background:#8f6332}
  .placar{font-family:ui-monospace,monospace;font-size:13px;margin-top:14px;line-height:1.65}
  .veredito{margin-top:10px;padding:9px;border-radius:4px;font-size:14px;
    background:#e6d3ae;border:1px solid #a8842c}
  .erro{color:#b03a2e;font-family:ui-monospace,monospace;font-size:13px;margin-top:8px}
  footer{margin-top:24px;text-align:center;color:#d9bd93;font-style:italic;font-size:13px}
</style>
</head>
<body>
<div class="terra">
  <header>
    <h1>Formigueiro · ARA 958</h1>
    <p>Enxames Robóticos — muitos robôs simples resolvendo juntos o complexo, em simulação rotulada.</p>
  </header>
  <div class="aviso">SIMULAÇÃO: formigas-robô fictícias numa arena de brinquedo. Não controla
  robôs reais; serve para estudar regras locais, feromônio e tolerância a falhas.</div>
  <div class="palco">
    <div class="corte"><svg id="corte" viewBox="0 0 800 560" role="img"
      aria-label="Formigueiro visto em corte, com túneis, câmaras e formigas-robô carregando comida"></svg></div>
    <aside class="painel">
      <h2>Soltar o enxame</h2>
      <label>Robôs <output id="o-n">36</output></label>
      <input id="n" type="range" min="6" max="90" value="36">
      <label>Falhas no meio <output id="o-f">5</output></label>
      <input id="f" type="range" min="0" max="30" value="5">
      <label>Passos <output id="o-p">400</output></label>
      <input id="p" type="range" min="100" max="800" step="50" value="400">
      <button id="soltar" type="button">Simular enxame</button>
      <div class="placar" id="placar"></div>
      <div class="veredito" id="veredito"></div>
      <div class="erro" id="erro"></div>
    </aside>
  </div>
  <footer>Modelo local e privado em 127.0.0.1:9580 · sem rede, sem telemetria, sem robô de verdade.</footer>
</div>
<script>
var svg=document.getElementById("corte");
function X(x){return 40+(x/100)*720} function Y(y){return 60+(y/70)*440}
function el(nome,attrs){var e=document.createElementNS("http://www.w3.org/2000/svg",nome);
  for(var k in attrs)e.setAttribute(k,attrs[k]);return e}
function desenharTerra(){
  svg.innerHTML="";
  var estratos=["#6b4a2a","#5d3d24","#4a2f1b","#3d2716","#2e1d10"];
  estratos.forEach(function(cor,i){
    svg.appendChild(el("rect",{x:0,y:i*112,width:800,height:112,fill:cor}));
  });
  // Grama e pedrinhas na superfície.
  for(var gx=8;gx<800;gx+=16){
    svg.appendChild(el("path",{d:"M"+gx+" 8 q3 -8 7 0",stroke:"#7fae5a","stroke-width":2.5,fill:"none"}));
  }
  for(var i=0;i<70;i++){
    var px=(i*97)%790+5, py=30+(i*61)%510;
    svg.appendChild(el("circle",{cx:px,cy:py,r:2+(i%3),fill:"rgba(0,0,0,.25)"}));
  }
  // Túnel principal sinuoso ligando as câmaras.
  svg.appendChild(el("path",{d:"M"+X(12)+" "+Y(35)+" C "+X(34)+" "+Y(22)+", "+X(44)+" "+Y(48)+
    ", "+X(50)+" "+Y(35)+" S "+X(74)+" "+Y(24)+", "+X(88)+" "+Y(35),
    stroke:"#241608","stroke-width":34,fill:"none","stroke-linecap":"round"}));
  svg.appendChild(el("path",{d:"M"+X(12)+" "+Y(35)+" C "+X(34)+" "+Y(22)+", "+X(44)+" "+Y(48)+
    ", "+X(50)+" "+Y(35)+" S "+X(74)+" "+Y(24)+", "+X(88)+" "+Y(35),
    stroke:"#8a6238","stroke-width":24,fill:"none","stroke-linecap":"round"}));
  // Câmaras do ninho e da comida.
  [[12,"NINHO"],[88,"COMIDA"]].forEach(function(par){
    svg.appendChild(el("ellipse",{cx:X(par[0]),cy:Y(35),rx:56,ry:64,fill:"#8a6238",
      stroke:"#241608","stroke-width":5}));
    var t=el("text",{x:X(par[0]),y:Y(35)+96,"text-anchor":"middle","font-family":"monospace",
      "font-size":13,fill:"#f3e2c7"});t.textContent=par[1];svg.appendChild(t);
  });
  // Folhas de comida empilhadas na câmara direita.
  for(var f=0;f<7;f++){
    svg.appendChild(el("ellipse",{cx:X(88)-26+(f%3)*26,cy:Y(35)+22-Math.floor(f/3)*20,
      rx:15,ry:8,fill:"#7fae5a",transform:"rotate(-18 "+X(88)+" "+Y(35)+")"}));
  }
  // Pedras que o enxame contorna.
  [[50,18],[50,54]].forEach(function(p){
    svg.appendChild(el("circle",{cx:X(p[0]),cy:Y(p[1]),r:62,fill:"#6e6e6e",
      stroke:"#4c4c4c","stroke-width":4}));
    svg.appendChild(el("circle",{cx:X(p[0])-18,cy:Y(p[1])-16,r:16,fill:"#8a8a8a"}));
  });
}
var anim=null;
function mostrar(r){
  desenharTerra();
  var camada=el("g",{});svg.appendChild(camada);
  var formigas=r.quadros[0].robos.map(function(){
    var g=el("g",{});
    g.innerHTML='<line x1="-6" y1="4" x2="-10" y2="9" stroke="#1d1208" stroke-width="1.8"/>'
      +'<line x1="0" y1="4" x2="0" y2="10" stroke="#1d1208" stroke-width="1.8"/>'
      +'<line x1="6" y1="4" x2="10" y2="9" stroke="#1d1208" stroke-width="1.8"/>'
      +'<ellipse cx="-8" cy="0" rx="7" ry="5" fill="#3a2412"/>'
      +'<ellipse cx="0" cy="0" rx="5" ry="4" fill="#54381a"/>'
      +'<circle cx="7" cy="-1" r="4" fill="#3a2412"/>'
      +'<path d="M10 -4 q4 -5 8 -5" stroke="#1d1208" stroke-width="1.6" fill="none"/>'
      +'<ellipse class="folha" cx="13" cy="-8" rx="8" ry="4.5" fill="#7fae5a" style="display:none"/>';
    camada.appendChild(g);return g;
  });
  if(anim)cancelAnimationFrame(anim);
  var t0=performance.now(), duracao=11000;
  function passo(agora){
    var f=((agora-t0)/duracao)%1;
    var pos=f*(r.quadros.length-1);
    var i=Math.min(r.quadros.length-2,Math.floor(pos));
    var frac=pos-i;
    var a=r.quadros[i].robos,b=r.quadros[i+1].robos;
    formigas.forEach(function(g,j){
      if(!a[j]||!b[j])return;
      var x=a[j][0]+(b[j][0]-a[j][0])*frac;
      var y=a[j][1]+(b[j][1]-a[j][1])*frac;
      var rumo=b[j][0]>=a[j][0]?1:-1;
      g.setAttribute("transform","translate("+X(x)+","+Y(y)+") scale("+rumo+",1)");
      g.setAttribute("opacity",a[j][3]?1:0.35);
      g.querySelector(".folha").style.display=a[j][2]?"":"none";
    });
    anim=requestAnimationFrame(passo);
  }
  anim=requestAnimationFrame(passo);
  var s=r.resumo;
  document.getElementById("placar").innerHTML=
    "entregas: "+s.entregas+"<br>cobertura: "+s.cobertura_pct+"% da arena<br>"+
    "ativos: "+s.robos_ativos+" · falhos: "+s.robos_falhos+"<br>"+
    "distância média: "+s.distancia_media+"<br>feromônio máx.: "+s.feromonio_max;
  document.getElementById("veredito").textContent=r.veredito;
}
function ligar(id,outId){
  var inp=document.getElementById(id);
  inp.addEventListener("input",function(){
    document.getElementById(outId).textContent=inp.value});
}
ligar("n","o-n");ligar("f","o-f");ligar("p","o-p");
document.getElementById("soltar").addEventListener("click",function(){
  var corpo={n_robos:Number(document.getElementById("n").value),
    falhas:Number(document.getElementById("f").value),
    passos:Number(document.getElementById("p").value)};
  fetch("/api/simular",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify(corpo)}).then(function(r){return r.json()}).then(function(r){
      if(r.erro)throw new Error(r.erro);
      document.getElementById("erro").textContent="";mostrar(r);
    }).catch(function(e){document.getElementById("erro").textContent="erro: "+e.message});
});
fetch("/api/demo").then(function(r){return r.json()}).then(mostrar)
  .catch(function(e){document.getElementById("erro").textContent="erro: "+e.message});
</script>
</body>
</html>
"""
