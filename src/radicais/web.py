"""UI-objeto do ARA 587: uma mochila de trilha com mosquetões e o
checklist plastificado pendurado nela.

A mochila (tampa, bolsos, fitas com fivelas, zíper) guarda as aventuras
no bolso frontal e as etiquetas de revisão dos equipamentos no bolso de
baixo; os mosquetões laterais trocam a modalidade; o cartão plastificado
— brilhante, com furos e argola — é o checklist que se marca com caneta,
chamando a API local a cada item. Sem CDN, sem fonte externa.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 587 — Esportes Radicais · mochila de trilha</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Verdana,Geneva,sans-serif;color:#24331f;min-height:100vh;
padding:24px 14px 42px;
background:
 repeating-radial-gradient(circle at 18% 12%,transparent 0 46px,rgba(255,255,255,.045) 46px 48px),
 repeating-radial-gradient(circle at 84% 78%,transparent 0 60px,rgba(0,0,0,.10) 60px 62px),
 linear-gradient(#33513a,#22392a 70%,#1a2c20)}
h1{color:#f2ead8;text-align:center;margin:0;font-size:29px;letter-spacing:.5px}
.sub{color:#cfe0c2;text-align:center;margin:6px 0 4px;font-size:14px}
.ressalva{max-width:900px;margin:10px auto 20px;background:#f7e8b8;color:#5c4510;
border:2px dashed #a8842c;border-radius:6px;padding:8px 14px;font-size:13px;text-align:center}
.cena{max-width:940px;margin:0 auto;display:flex;gap:26px;align-items:flex-start;
justify-content:center;flex-wrap:wrap}
/* ---------- a mochila ---------- */
.mochila{position:relative;width:430px;max-width:94vw;background:linear-gradient(100deg,#c96a26,#b3561a 55%,#9c4713);
border:3px solid #6e2f0b;border-radius:150px 150px 34px 34px;padding:64px 34px 26px;
box-shadow:0 22px 44px rgba(0,0,0,.5),inset 0 0 0 4px rgba(255,255,255,.06)}
.mochila:before,.mochila:after{content:"";position:absolute;top:66px;width:34px;height:250px;
border:9px solid #7a3c10;border-radius:26px;z-index:-1}
.mochila:before{left:-30px}.mochila:after{right:-30px}
.tampa{position:absolute;top:-6px;left:52px;right:52px;height:104px;
background:linear-gradient(#d97c33,#c05e1d);border:3px solid #6e2f0b;
border-radius:120px 120px 26px 26px;box-shadow:0 6px 12px rgba(0,0,0,.3)}
.tampa .etiqueta{position:absolute;left:50%;top:26px;transform:translateX(-50%) rotate(-2deg);
background:#f2ead8;border:2px dashed #8a6a3a;border-radius:4px;padding:4px 12px;
font-weight:bold;letter-spacing:2px;font-size:13px;color:#6e2f0b;white-space:nowrap}
.fita{position:absolute;top:92px;width:20px;height:170px;background:#33513a;
border-left:2px dashed #cfe0c2;border-right:2px dashed #cfe0c2}
.fita.esq{left:74px}.fita.dir{right:74px}
.fivela{position:absolute;top:238px;width:34px;height:24px;border:4px solid #3c3c3c;
border-radius:5px;background:transparent}
.fivela.esq{left:67px}.fivela.dir{right:67px}
.ziper{height:8px;margin:36px 6px 14px;border-radius:4px;
background:repeating-linear-gradient(90deg,#444 0 6px,#999 6px 9px)}
.bolso{background:rgba(0,0,0,.16);border:2px dashed rgba(242,234,216,.55);
border-radius:18px;padding:12px 14px;margin-bottom:14px;color:#fdf6e3}
.bolso h2{margin:0 0 8px;font-size:13px;letter-spacing:2.5px;text-transform:uppercase;color:#ffe1b8}
.aventura{display:block;width:100%;text-align:left;font:inherit;font-size:14px;cursor:pointer;
background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.35);border-radius:10px;
color:#fdf6e3;padding:7px 10px;margin-bottom:7px}
.aventura:hover{background:rgba(255,255,255,.22)}
.aventura.ativa{background:#f2ead8;color:#6e2f0b;font-weight:bold}
.aventura small{display:block;font-weight:normal;opacity:.85;margin-top:2px}
.etiqueta-eq{display:flex;justify-content:space-between;gap:8px;font-size:13px;
padding:5px 2px;border-bottom:1px dotted rgba(255,255,255,.4)}
.selo{border-radius:9px;padding:0 8px;font-size:11.5px;font-weight:bold;white-space:nowrap}
.selo.vencida{background:#b3402e;color:#fff}
.selo.vence_em_ate_30_dias{background:#e8b13c;color:#4a3205}
.selo.em_dia{background:#2e7d4f;color:#fff}
/* ---------- mosquetões ---------- */
.mosquetoes{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:2px 0 14px}
.mosqueton{font:inherit;font-size:12.5px;cursor:pointer;background:none;border:none;color:#ffe1b8;
display:flex;flex-direction:column;align-items:center;gap:1px;padding:0}
.mosqueton .aro{width:26px;height:44px;border:5px solid #b9c2c9;border-radius:16px;
position:relative;box-shadow:inset 0 0 4px rgba(0,0,0,.4)}
.mosqueton .aro:after{content:"";position:absolute;right:-5px;top:8px;width:5px;height:26px;
background:#7d8891;border-radius:3px}
.mosqueton.ativo{color:#fff;font-weight:bold}
.mosqueton.ativo .aro{border-color:#ffd34d;transform:rotate(-8deg)}
/* ---------- checklist plastificado ---------- */
.plastificado{position:relative;width:350px;max-width:94vw;margin-top:44px;transform:rotate(1.6deg);
background:linear-gradient(115deg,#ffffff 0%,#f4f1e4 45%,#ffffff 62%,#ece7d2 100%);
border:2px solid #b9b29a;border-radius:12px;padding:30px 22px 18px;
box-shadow:0 18px 36px rgba(0,0,0,.45)}
.plastificado:before{content:"";position:absolute;inset:0;border-radius:12px;pointer-events:none;
background:linear-gradient(115deg,transparent 38%,rgba(255,255,255,.75) 48%,transparent 58%)}
.argola{position:absolute;top:-30px;left:50%;transform:translateX(-50%);width:34px;height:58px;
border:6px solid #b9c2c9;border-radius:20px;box-shadow:inset 0 0 4px rgba(0,0,0,.35)}
.furo{position:absolute;top:10px;width:14px;height:14px;border-radius:50%;
background:#22392a;box-shadow:inset 0 2px 3px rgba(0,0,0,.7)}
.plastificado h2{margin:0 0 2px;font-size:17px;letter-spacing:1px;color:#2e4634;text-align:center}
.plastificado .quem{text-align:center;font-size:12.5px;color:#7a7460;margin-bottom:12px}
.item{display:flex;align-items:center;gap:10px;font-size:15px;padding:6px 4px;cursor:pointer;
border-bottom:1px solid #e3ddc8}
.item input{width:19px;height:19px;accent-color:#2e7d4f;cursor:pointer}
.item.feito{color:#2e7d4f}
.item.feito span{text-decoration:line-through;text-decoration-thickness:2px}
.medidor{height:16px;background:#e3ddc8;border-radius:9px;overflow:hidden;margin:14px 0 6px}
.medidor i{display:block;height:100%;background:#c46a1b;transition:width .3s}
.medidor i.cheio{background:#2e7d4f}
#resumo-check{text-align:center;font-size:14px;min-height:38px}
#resumo-check .bloqueio{color:#b3402e;font-weight:bold}
#resumo-check .ok{color:#2e7d4f;font-weight:bold}
.rodape{text-align:center;color:#a9c39a;margin-top:26px;font-size:12.5px}
@media(max-width:640px){.plastificado{margin-top:56px}}
</style></head><body>
<h1>ARA 587 — Esportes Radicais</h1>
<p class="sub">a mochila que organiza a aventura antes de sair de casa · 100% local</p>
<p class="ressalva"><strong>Organização apenas:</strong> não substitui instrução
profissional, não avalia risco real, condições do local/tempo nem aptidão de
pessoas ou equipamentos. Checklist completo não é autorização nem garantia de segurança.</p>

<div class="cena">
  <div class="mochila">
    <div class="tampa"><div class="etiqueta">ARA · 587</div></div>
    <div class="fita esq"></div><div class="fita dir"></div>
    <div class="fivela esq"></div><div class="fivela dir"></div>
    <div class="ziper"></div>
    <div class="mosquetoes" id="mosquetoes" title="mosquetões: trocam a modalidade"></div>
    <div class="bolso">
      <h2>Bolso frontal · aventuras</h2>
      <div id="aventuras">abrindo a mochila…</div>
    </div>
    <div class="bolso">
      <h2>Bolso de baixo · revisão informada</h2>
      <div id="equipamentos"></div>
    </div>
  </div>

  <div class="plastificado">
    <div class="argola"></div>
    <div class="furo" style="left:26px"></div>
    <div class="furo" style="right:26px"></div>
    <h2 id="titulo-check">Checklist plastificado</h2>
    <p class="quem" id="quem-check">marque com a caneta o que já conferiu</p>
    <div id="itens"></div>
    <div class="medidor"><i id="barra" style="width:0%"></i></div>
    <p id="resumo-check"></p>
  </div>
</div>
<p class="rodape">servidor só em 127.0.0.1:5870 · sem conta, sem nuvem, sem telemetria ·
revisão calculada só da data + intervalo que você informar</p>

<script>
var demo=null, modalidadeAtual="trilha", marcadosAtual=[], aventuraAtual=null;
function el(id){return document.getElementById(id)}
function fmtData(iso){return iso.slice(8,10)+"/"+iso.slice(5,7)+"/"+iso.slice(0,4)}
function seloTexto(e){
  if(e.status_revisao_informada==="vencida")return "vencida há "+(-e.dias_ate_revisao)+"d";
  if(e.status_revisao_informada==="vence_em_ate_30_dias")return "vence em "+e.dias_ate_revisao+"d";
  return "em dia";
}
function desenharMosquetoes(){
  var caixa=el("mosquetoes"); caixa.innerHTML="";
  demo.modalidades_disponiveis.forEach(function(m){
    var b=document.createElement("button");
    b.className="mosqueton"+(m.id===modalidadeAtual?" ativo":"");
    b.innerHTML='<span class="aro"></span><span>'+m.nome.split(" /")[0]+"</span>";
    b.onclick=function(){modalidadeAtual=m.id;aventuraAtual=null;marcadosAtual=[];
      desenharMosquetoes();desenharAventuras();avaliar();};
    caixa.appendChild(b);
  });
}
function desenharAventuras(){
  var caixa=el("aventuras"); caixa.innerHTML="";
  demo.aventuras.lista.forEach(function(a){
    var b=document.createElement("button");
    b.className="aventura"+(aventuraAtual===a.nome?" ativa":"");
    var quando=a.dias_ate<0?("há "+(-a.dias_ate)+" dia(s)"):
      a.dias_ate===0?"é hoje":("em "+a.dias_ate+" dia(s)");
    b.innerHTML=a.nome+"<small>"+a.modalidade_nome+" · "+fmtData(a.data)+" ("+quando+") · checklist "+
      String(a.checklist.pct).replace(".",",")+"%</small>";
    b.onclick=function(){
      aventuraAtual=a.nome; modalidadeAtual=a.modalidade;
      marcadosAtual=a.checklist.itens.filter(function(i){return i.marcado})
        .map(function(i){return i.id});
      desenharMosquetoes();desenharAventuras();avaliar();
    };
    caixa.appendChild(b);
  });
}
function desenharEquipamentos(){
  var caixa=el("equipamentos"); caixa.innerHTML="";
  demo.equipamentos.lista.forEach(function(e){
    var d=document.createElement("div"); d.className="etiqueta-eq";
    d.innerHTML="<span>"+e.nome.replace(" (exemplo)","")+"<br><small>próxima: "+
      fmtData(e.proxima_revisao_calculada)+"</small></span>"+
      '<span class="selo '+e.status_revisao_informada+'">'+seloTexto(e)+"</span>";
    caixa.appendChild(d);
  });
}
function avaliar(){
  fetch("/api/checklist",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({modalidade:modalidadeAtual,marcados:marcadosAtual})})
  .then(function(r){return r.json()}).then(function(c){
    el("titulo-check").textContent="Checklist · "+c.modalidade_nome;
    el("quem-check").textContent=aventuraAtual?aventuraAtual:
      "marque com a caneta o que já conferiu";
    var caixa=el("itens"); caixa.innerHTML="";
    c.itens.forEach(function(item){
      var rot=document.createElement("label");
      rot.className="item"+(item.marcado?" feito":"");
      var cb=document.createElement("input"); cb.type="checkbox"; cb.checked=item.marcado;
      cb.onchange=function(){
        if(cb.checked)marcadosAtual.push(item.id);
        else marcadosAtual=marcadosAtual.filter(function(x){return x!==item.id});
        avaliar();
      };
      var sp=document.createElement("span"); sp.textContent=item.rotulo;
      rot.appendChild(cb); rot.appendChild(sp); caixa.appendChild(rot);
    });
    var barra=el("barra"); barra.style.width=c.pct+"%";
    barra.className=c.checklist_completo?"cheio":"";
    el("resumo-check").innerHTML=c.checklist_completo?
      '<span class="ok">'+c.concluidos+"/"+c.total_itens+" · 100% marcado</span><br>"+
      "<small>só organização — não é avaliação de risco</small>":
      c.concluidos+"/"+c.total_itens+" · "+String(c.pct).replace(".",",")+"%<br>"+
      '<span class="bloqueio">bloqueio: falta confirmar '+c.bloqueios.join(", ")+"</span>";
  });
}
fetch("/api/demo").then(function(r){return r.json()}).then(function(d){
  demo=d;
  var primeira=d.aventuras.lista.filter(function(a){return a.status!=="passada"})[0];
  aventuraAtual=primeira.nome; modalidadeAtual=primeira.modalidade;
  marcadosAtual=primeira.checklist.itens.filter(function(i){return i.marcado})
    .map(function(i){return i.id});
  desenharMosquetoes(); desenharAventuras(); desenharEquipamentos(); avaliar();
});
</script></body></html>
"""
