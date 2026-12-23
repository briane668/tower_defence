(()=>{
const R={};
window.botShoot=function(acc){if(playerCd>0)return;if((window.drawLeft=(window.drawLeft||0)-1/15)>0)return;window.drawLeft=curW().xb?.1:heroDraw()/1000+.15;const al=enemies.filter(e=>!e.gone&&e.x<WX);let t=null;
  for(const e of al)if(!t||e.x>t.x)t=e;const bt=bats.filter(b=>b.st!=='dead').sort((a,b)=>b.x-a.x)[0];
  let tx,ty,vx=0;if(bt&&(!t||bt.x>t.x-100)){tx=bt.x;ty=bt.y}else if(t){tx=t.x;ty=GROUND-t.cy-t.T.k*AH*.75;vx=t.st==='walk'?t.spd:0}else{const g=wargs.find(g=>g.st!=='dead');if(!g)return;tx=g.x+30;ty=GROUND-50;vx=g.st==='run'?g.spd:0}
  const p=playerPos(),v=curW().xb?curW().v*(1+.03*HS('rng')):heroMaxV();let sol=null,X=tx;for(let i=0;i<3;i++){sol=solve(p.x,p.y,X,ty,v);if(!sol)return;X=tx+vx*sol.t/((curW().vM||1)*(1+.08*HS('spd')))}
  const a=Math.atan2(sol.vy,sol.vx)+(Math.random()-.5)*acc;aim.on=true;aim.t0=performance.now()-9000;aim.x=p.x+Math.cos(a)*300;aim.y=p.y+Math.sin(a)*300;release()};
window.botShop=function(){let g=0;const tryB=id=>{const c=costs[id]();if(c!==undefined&&S.gold>=c&&canPrep()){S.gold-=c;buy[id]();return true}return false};
  for(let it=0;it<40;it++){let did=false;
    if(S.hp<S.maxHp*.6&&tryB('bFix'))did=true;
    else if(tryB('bFloor'))did=true;
    else if(S.sk.blast<2&&S.gold>=skCost(S.sk.blast)){S.gold-=skCost(S.sk.blast);S.sk.blast++;did=true}
    else if((S.cLv||1)%5!==0&&S.cLv<20&&S.gold>cCost(S.cLv)*1.0&&tryB('bCastle'))did=true;
    else if(tryB('bWall'))did=true;
    else if(S.cLv%5===0&&tryB('bCastle'))did=true;
    else if(S.sup.length<lim('sup')&&S.gold>=SUP_COST[S.sup.length]){const k=['forge','infirm','vault','watch','chapel'].find(k=>!S.sup.includes(k));S.gold-=SUP_COST[S.sup.length];S.sup.push(k);buildSupport();did=true}
    else if(tryB('bBal')||tryB('bCat'))did=true;
    else if(S.sk.multi<2&&S.gold>=skCost(S.sk.multi)){S.gold-=skCost(S.sk.multi);S.sk.multi++;did=true}
    else{const opts=[];S.crew.forEach((c,i)=>{for(const k of ['w','s','r']){const cost=eqCost(c.eq[k]);if(cost!==undefined)opts.push([cost,i,k])}});opts.sort((a,b)=>a[0]-b[0]);
      if(opts.length&&S.gold>=opts[0][0]){S.gold-=opts[0][0];S.crew[opts[0][1]].eq[opts[0][2]]++;did=true}
      else if(tryB('bDmg'))did=true}
    if(!did)break}
  const h=hero();const order=['base','dmg','dmg','draw','crit','dmg','heavy','spd','draw','crit','rng','dmg','heavy','spd','armor','chain','rng','heart','dmg','dmg','crit','draw','spd','rng','dmg'];
  while(h.pts>0){const k=order.find(k=>HS(k)<TAL[k].max&&reqOk(k));if(!k)break;h.pts--;h.st[k]=HS(k)+1}
  S.crew.forEach(c=>{if(canPromote(c))c.cls=CLS[c.cls].next[Math.random()*CLS[c.cls].next.length|0]})};
window.botCards=function(){let n=0;while(cardOpen&&n<10){n++;if(cardMode==='event'){const ok=curEv.o.map((o,i)=>!o.ok||o.ok());pickCard(ok[0]?0:1)}else pickCard(cardChoices[0])}};
window.botNight=function(acc){window.KO={};const _k=kill;startWave();let t=0,steps=0;const dt=1/30,ws=S.hp;let minHp=S.hp,bossT=0,dmgT=0,lastHp=S.hp;
  while(!over&&!inBreak&&steps<30*400){for(const k in skCd)skCd[k]=Math.max(0,skCd[k]-dt);playerCd=Math.max(0,playerCd-dt);update(dt);steps++;if(enemies.some(e=>e.T.boss&&!e.gone))bossT+=dt;if(steps%2===0)botShoot(acc);minHp=Math.min(minHp,S.hp);
    if(S.hp<lastHp)dmgT+=lastHp-S.hp;lastHp=S.hp}
  const left=steps>=30*400?JSON.stringify({en:enemies.filter(e=>!e.gone).map(e=>[e.k,Math.round(e.x),e.st,Math.round(e.hp)]),bats:bats.filter(b=>b.st!=='dead').length,rams:rams.length,m:mounds.length,ref:reforms.length,w:wargs.length,ts:toSpawn,q:spawnQ.length,bq:bossQ.length,bp:bossPending}):'';const ko=JSON.stringify(KO);return {ko,left,boss:Math.round(bossT),relic:S.relic,cards:Object.values(S.perks).reduce((a,b)=>a+b,0),dmg:Math.round(dmgT),n:S.wave,sec:Math.round(steps/30),hpStart:Math.round(ws),hpEnd:Math.round(S.hp),minHp:Math.round(minHp),max:S.maxHp,gold:S.gold,over,kills:S.kills,lv:hero().lv,fl:S.floors,cLv:S.cLv}};
})();
