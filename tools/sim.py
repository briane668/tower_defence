"""Run the game's fixed-step campaign bot in Chromium, without editing index.html."""
import argparse
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
ORIGIN = "http://127.0.0.1:8765/"
MATTER = Path("node_modules/matter-js/build/matter.min.js")


def test_page():
    # Only the in-memory page gets the bot and counters. Fail if an anchor moves.
    html = (ROOT / "index.html").read_text()
    hooks = {
        "function release(){": (TOOLS / "bot.js").read_text() + """
window.simReady=()=>!!(sprOk && AD && M && engine && BGn===3 && CIok());
window.simBuilds=()=>{
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  metrics={shots:0,arrows:0,power:0,blast:0,splash:0};
  S=fresh();S.wave=5;inBreak=true;paused=false;nightEnd();
  check(cardMode==='loot'&&new Set(cardChoices).size===3,'boss choices');
  pickCard(cardChoices[0]);botCards();check(kit().owned.length===1,'first drop');
  S.wave=12;Object.assign(hero().st,{armor:1,chain:1,heart:1});
  for(const id in LEGENDS)equipLegend(id);
  setMenu(true);ui();$('talentTab').click();
  $('talents').open=true;$('gearBox').open=true;
  $('paths').querySelector('[data-path=chain]').click();
  document.querySelector('[data-tab=hero]').click();
  $('loadout').querySelector('[data-item=giant]').click();
  check(activePath('chain')&&wearing('giant'),'switch');
  saveGame();continueRun();check(activePath('chain')&&wearing('giant'),'restore');
  const shoot=n=>{
    arrows=[];playerCd=0;S.shots=n-1;
    Object.assign(aim,{on:true,x:750,y:GROUND-35,t0:performance.now()-heroDraw()-45});
    release();draw();return arrows[0];
  };
  const gear=S.kit,path=hero().path;S.perks={};S.kit={owned:[],slots:{}};hero().path=null;hero().st={...hero().st,armor:0,chain:0,heart:0};
  let plain=shoot(1);check(plain.full&&plain.perfect&&!plain.pierce&&!plain.punch,'plain arrow');
  S.perks={drill:1,punch:1};plain=shoot(1);check(plain.pierce===2&&plain.punch,'blessed arrow');
  S.perks={};S.kit=gear;hero().path=path;Object.assign(hero().st,{armor:1,chain:1,heart:1});
  shoot(4);check(arrows.length===11,'rain');
  hero().path='armor';const heavy=shoot(1);
  check(heavy.giant&&heavy.force===6,'heavy');
  hero().path='heart';equipLegend('phoenix');
  const fireShot=shoot(5);
  check(fireShot.phoenix&&fireShot.precise&&perfectWindow()===470,'phoenix');
  headEffects(fireShot,{},true);check(arrows.length===3,'split');
  headEffects(arrows[1],{},true);check(arrows.length===3,'secondary');
  headEffects(shoot(6),{},true);check(focusTime>0,'focus');
  S.sk.multi=5;check(volleySize(true,false)===7,'multi evolution');
  S.wave=15;nightEnd();pickCard(cardChoices[0]);
  check(victory&&S.mythic===1,'final reward');
  $('cont').click();botCards();saveGame();continueRun();
  check(endless&&S.wave===15,'extended restore');
  return 'Build checks passed';
};
window.simProgress=()=>{
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  expertMode=false;S=fresh();S.wave=1;inBreak=true;paused=false;S.gold=1000;hero().pts=1;ui();
  check(!$('brk').hidden&&!$('offers'),'single prep entry');
  $('prepBtn').click();ui();$('talentTab').click();
  check($('heroPanel').getClientRects().length&&$('talentTab').textContent.includes('1'),'early talents');
  $('learn').click();ui();check(HS('base')===1&&hero().pts===0,'learn');
  document.querySelector('[data-tab=castle]').click();
  const hp=wallMax(2);
  check($('clNext').textContent.includes('→ '+hp),'castle preview');
  $('bCastle').click();ui();check(S.cLv===2&&S.maxHp===hp,'castle purchase');
  check(!$('mus')&&!$('musicLevel')&&$('snd'),'no music, sound toggle stays');
  // One base: only growing it raises the keep, recruiting never moves the hero.
  expertMode=true;S=fresh();S.gold=1e6;inBreak=true;rebuildAll();setMenu(true);ui();draw();
  let heroY=playerPos().y;const count=(id,kind)=>$(id).querySelectorAll(kind).length;
  const caps=[];
  for(let level=1;level<=5;level++){
    if(level>1)$('bCastle').click();
    ui();draw();
    check(S.cLv===level&&roofY()===GROUND-BASE-lim('floors')*FH&&playerPos().y<=heroY+1,'keep height at base '+level);heroY=playerPos().y;
    check(count('roomSlots','.lock')===5-lim('floors')&&count('supSlots','.lock')===4-lim('sup'),'locked slots at base '+level);
    check($('bBal').disabled===(level<2)&&$('bCat').disabled===(level<3),'weapon mounts at base '+level);
    while($('roomSlots').querySelector('.add')){$('roomSlots').querySelector('.add').click();ui();draw()}
    while($('supSlots').querySelector('.add')){$('supSlots').querySelector('.add').click();ui();$('supList').querySelector('button').click();ui();draw()}
    check(S.floors===lim('floors')&&S.crew.length===S.floors&&Math.abs(playerPos().y-heroY)<1,'recruits fill rooms at base '+level);
    caps.push(S.floors+'/'+S.sup.length+'/'+S.maxHp);
  }
  check(caps.join(' ')==='2/0/100 3/1/207 4/2/364 5/3/580 5/4/640','slots per base '+caps);
  const spent=S.gold,first=S.sup[0];
  $('supSlots').querySelector('[data-raze="0"]').click();ui();check(S.sup.length===4,'first tap only asks');
  $('supSlots').querySelector('[data-raze="0"]').click();ui();
  check(S.sup.length===3&&!S.sup.includes(first)&&S.gold===spent+250,'facility refund');
  // The field widens step by step, and a shorter one never gives less time to react.
  S=fresh();endless=inBreak=false;camZ=null;let last=9;
  for(let w=1;w<=NIGHTS;w++){
    S.wave=w;S.cLv=w<5?1:w<8?2:w<11?3:5;const z=fieldView().z;
    check(z<=last&&(w===1||last-z<.2),'gradual view '+w+' '+z);last=z;
    const room=v=>WX-(W-110)*(1-1/v);check(Math.abs(room(z)/marchPace()-room(keepZoom(5)))<1,'march time '+w);
  }
  check(last===keepZoom(5),'full view at the end');
  S.cLv=1;check(fieldView().z===keepZoom(2)||fieldView().z===last,'low keep');
  S.wave=1;camZ=keepZoom(2);S.wave=9;S.cLv=5;moveCamera(1/60);check(camZ<keepZoom(2)&&camZ>keepZoom(2)-.03,'camera glides');camZ=null;inBreak=true;
  // The 20-level castle converts without losing anything built.
  for(const [old,level] of [[{cLv:1},1],[{cLv:7,wallLv:2,floors:3},2],[{cLv:4,wallLv:1,floors:2},1],[{cLv:12,wallLv:3,floors:4,sup:['forge','vault'],cat:1},3],[{cLv:20,wallLv:4,floors:5,sup:['forge','vault','watch','infirm']},5]]){
    S=Object.assign(fresh(),{v:undefined},old);rebuildAll();
    check(S.cLv===level&&S.floors<=lim('floors')&&S.sup.length<=lim('sup')&&S.wallLv>=(old.wallLv||1),'old castle '+old.cLv+' → '+S.cLv);
    const again=S.cLv;rebuildAll();check(S.cLv===again,'converts once');
  }
  setMenu(false);expertMode=true;S=fresh();S.gold=1000;ui();
  check($('dmgHint').textContent.includes('36 → 41'),'short bow preview');
  $('bDmg').click();ui();
  check(S.dmgLvl===1&&S.gold===960&&$('dmgHint').textContent.includes('41 → 47'),'upgrade');
  S.sk.multi=1;
  check(offerEffect('multi').includes('冷卻'),'even multi rank');
  S.sk.multi=2;
  check(offerEffect('multi').includes('3 → 4'),'odd multi rank');
  S.sk.blast=1;
  check(offerEffect('blast').includes('90 → 105'),'blast rank');
  S.wep.eq='xlight';ui();
  check($('dmgHint').textContent.includes('弩箭 52 → 59'),'crossbow preview');
  const counts=[];
  for(const [wave,extra] of [[10,0],[11,20],[16,35],[21,50],[26,65],[31,65]]){
    S.wave=wave;enemies=[];toSpawn=100;spawnQ=Array(100).fill('zombie');
    while(toSpawn)spawnGroup(Math.min(toSpawn,toSpawn%3===0?1:2));
    check(!spawnQ.length&&enemies.length===100+extra,'reinforcements '+wave);
    counts.push(enemies.length);
  }
  return counts;
};
window.simReactions=()=>{
  metrics={shots:0,arrows:0,power:0,blast:0,splash:0};
  startWave();
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  const arrow={owner:'p',vx:-1100,vy:90,dmg:5,kind:'normal',st:'fly',punch:true};
  // Plain arrows, even at full draw, wound without stopping or pushing anyone.
  for(const kind of ['grunt','zombie','skel','brute'])for(const part of ['torso','head','sF']){
    enemies=[];toSpawn=1;spawnT=99;const roll=Math.random;Math.random=()=>.99;spawn(kind);const e=enemies[0];e.x=700;e.hp=e.max=9999;e.sidearm=e.gear=null;update(1/60);
    let from=e.x;for(let i=0;i<30;i++)update(1/60);const free=e.x-from;from=e.x;const hp=e.hp;
    const a={...arrow,punch:false,full:true,perfect:true,pierce:0,x:e.x,y:GROUND-20};
    hitEnemy(a,e,part,100,100);hitEnemy({...a,st:'fly',owner:0},e,part,100,100);
    check(a.st==='gone'&&e.hp<hp&&!e.kb&&!e.pin&&!e.stagger&&!e.legWear,'plain arrow '+kind+' '+part);
    for(let i=0;i<30;i++)update(1/60);Math.random=roll;
    check(Math.abs(e.x-from-free)<free*.05,'keeps walking '+kind+' '+part+' '+free+' '+(e.x-from));
  }
  enemies=[];
  const group=['grunt','zombie','skel','shield'].map((kind,i)=>{
    spawn(kind);
    const e=enemies.at(-1);e.x=780+i*90;return e;
  });
  update(.01);
  for(const e of group){
    hitEnemy({...arrow,x:e.x,y:GROUND-25},e,'torso',110,160);
    check(e.kb>0&&e.stuck.length===1,'physical impact '+e.k);
    check((inkFace(e)==='ouch')===(e.k==='grunt'),'expression '+e.k);
    check(e.flinch.gut===(e.k==='grunt'),'guard '+e.k);
  }
  update(.09);draw();
  const zombie=group[1];
  recoil(zombie,arrow,'sF');
  check(zombie.limp?.side==='F','limp');
  const fast=embed(arrow),slow=embed({...arrow,vx:-470});
  check(fast.length<slow.length&&fast.length<embed(arrow,1.55).length,'depth');
  for(let i=0;i<85;i++)update(1/30);
  draw();
  check(!zombie.limp,'limp recovery');
  S.wave=4;
  spawn('brute');
  const armored=enemies.at(-1);
  armored.x=1180;
  update(.01);draw();
  const shoot=(slot,x,y,extra={})=>{
    const it=armored.R.i[slot],p=SJ[it.key];
    const contact=l2w(it,armored.T.k,p.w*x,p.h*y);
    const a={...arrow,...contact,...extra};
    hitTest(a);
    return a;
  };
  const hp=armored.hp;
  shoot('head',.54,.23);
  check(armored.gear.head.hp===1&&armored.hp===hp,'helmet absorbs');
  shoot('head',.71,.61);
  check(armored.hp<hp&&armored.headHit&&armored.gear.head.hp===1,'uncovered face');
  shoot('head',.54,.23);
  check(!armored.gear.head&&debris.some(d=>d.slot==='head'),'helmet falls');
  const before=armored.hp;
  shoot('torso',.5,.7);
  check(armored.hp<before&&armored.gear.torso.hp===3,'uncovered abdomen');
  shoot('torso',.31,.29,{perfect:true,full:true,pierce:2});
  check(!armored.gear.torso&&debris.some(d=>d.slot==='torso'),'plate breaks');
  const guard=group[3];
  const shieldHit=opts=>hitShield({...arrow,x:guard.sh.x,y:guard.sh.y,...opts},guard);
  shieldHit({full:true,pierce:0});check(guard.shield.hp===4,'full draw wears shield');
  shieldHit({perfect:true,full:true,pierce:0});check(guard.shield.hp===1,'perfect wears shield');guard.shield.hp=6;
  shieldHit({full:true,pierce:1});
  check(guard.shield.hp===3,'shield cracks');
  shieldHit({kind:'pierce',pierce:3});
  check(!guard.shield,'shield breaks');
  update(.02);draw();
  check(guard.stagger>0&&guard.balance>0,'broken shield recoil');
  check(debris.some(d=>d.item==='arrow'),'deflected shaft');
  check(debris.some(d=>d.slot==='head'&&d.dent),'helmet dent');
  const armed=(kind,x)=>{
    spawn(kind);
    const e=enemies.at(-1);
    e.x=x;e.stopAt=x;e.at=2.4;
    if(kind==='spear')e.st='throw';
    e.R=rig(e.keys,e.x,GROUND,enemyPose(e),e.T.k,1,e.miss);
    return e;
  };
  const strike=(e,dist)=>{
    const w=heldWeapon(e);
    hitTest({...arrow,x:w.x+Math.cos(w.rot)*dist*w.sc,y:w.y+Math.sin(w.rot)*dist*w.sc});
    check(e.disarmed&&!heldWeapon(e),'disarm '+e.k);
  };
  const lancer=armed('spear',650),count=spears.length;
  strike(lancer,27);throwSpear(lancer);
  check(spears.length===count&&debris.filter(d=>d.item==='spear').length===1,'cancel windup');
  const released=armed('spear',510);
  throwSpear(released);
  check(!heldWeapon(released)&&spears.length===count+1,'released spear');
  detach(released,'fF',arrow);
  check(spears.length===count+1&&debris.filter(d=>d.item==='spear').length===1,'no duplicate after release');
  const fighter=armed('grunt',370);
  strike(fighter,12);
  fighter.x=WX-4-fighter.T.w/2;fighter.stagger=fighter.kb=0;fighter.at=1.099;
  const hpBefore=S.hp;
  update(.015);draw();
  check(S.hp<hpBefore&&fighter.st==='atk','unarmed strike');
  // Compare an actual face pixel with the guarding forearm in front of it.
  enemies=[];arrows=[];toSpawn=0;
  const orc=armed('brute',950);
  const helmet=orc.R.i.head,headMeta=SJ[helmet.key];
  hitTest({...arrow,...l2w(helmet,orc.T.k,headMeta.w*.54,headMeta.h*.23),full:true});
  check(!orc.gear.head&&orc.guardTime>0,'helmet loss triggers cover');
  for(let i=0;i<15;i++)update(1/60);
  const face=orc.R.i.head,arm=orc.R.i.fB,ap=SJ[arm.key];
  let protectedPoint;
  for(let u=.4;u<.92;u+=.04)for(let v=.3;v<.8;v+=.04){
    const x=headMeta.w*u,y=headMeta.h*v,pt=l2w(face,orc.T.k,x,y);
    const local=w2l(arm.x,arm.y,arm.rot,orc.T.k,...ap.pv,pt.x,pt.y);
    if(solid(face.key,x,y)&&solid(arm.key,...local))protectedPoint=pt;
  }
  check(protectedPoint,'visible forearm overlaps face');
  hitTest({...arrow,...protectedPoint});
  check(!orc.headHit&&(orc.stuck.at(-1)?.inst==='fB'||orc.miss.has('fB')),'arm intercepts headshot');
  for(let i=0;i<105;i++)update(1/60);
  check(!orc.cover,'guard expires');
  const soldier=armed('shield',740);
  const incoming={...arrow,x:941,y:GROUND-7,vx:-920,vy:-90};
  arrows.push(incoming);
  updateDefence(soldier,.02);
  check(!soldier.raise,'low shot does not trigger guard');
  incoming.y=GROUND-45;
  const rest=shieldGeo(soldier);
  for(let i=0;i<10;i++)updateDefence(soldier,1/60);
  arrows=[];
  soldier.R=rig(soldier.keys,soldier.x,GROUND,enemyPose(soldier),soldier.T.k,1,soldier.miss);
  soldier.sh=shieldGeo(soldier);
  check(soldier.sh.y<rest.y-8,'shield moves up');
  hitTest({...arrow,x:soldier.sh.x,y:soldier.sh.y-soldier.sh.h*.3});
  check(soldier.shield.hp===5,'raised shield intercepts arrow');
  for(let i=0;i<50;i++)updateDefence(soldier,1/60);
  check(!soldier.raise,'shield lowers');
  orc.hp=orc.max*.25;soldier.hp=soldier.max*.25;
  const origin=orc.x;
  for(let i=0;i<35;i++)update(1/60);
  check(orc.x<origin-15&&!soldier.fellBack,'only living orc retreats');
  for(let i=0;i<17;i++)update(1/60);
  const recovery=orc.x;
  for(let i=0;i<30;i++)update(1/60);
  check(orc.x>recovery&&!orc.retreat,'resumes advance');
  draw();
  // Heavy enemies kneel after repeated leg hits, then get up and walk on.
  enemies=[];arrows=[];wargs=[];toSpawn=0;
  const random=Math.random;Math.random=()=>.99;
  const run=seconds=>{for(let i=0;i<seconds*60;i++)update(1/60)};
  for(const kind of ['brute','ogre','ogreking','boss']){
    spawn(kind);
    const e=enemies.at(-1);e.x=700;e.hp=e.max=9999;e.throwIn=.5;
    update(1/60);
    const top=e.R.i.head.y,leg=extra=>hitEnemy({...arrow,x:e.x,y:GROUND-20,pierce:1,...extra},e,'sF',100,100);
    leg({owner:0});leg({secondary:'rain'});
    check(!e.legWear,'only aimed shots wear legs '+kind);
    leg({full:true});check(!(e.kneel>0),'one shot is not enough '+kind);
    leg({perfect:true,full:true});check(e.kneel>0,'kneel '+kind);
    e.kb=0;const x=e.x;
    run(.5);draw();
    check(e.x===x&&e.R.i.head.y>top+e.T.k*AH*.1,'head comes low '+kind);
    check(!boulders.length,'kneel interrupts throw');
    let hp=e.hp;hitEnemy({...arrow,dmg:100,x:e.x,y:e.R.i.head.y},e,'head',100,100);
    check(hp-e.hp>=100*(e.T.boss?2.2:2.7)*.92,'exposed head '+kind);
    e.kb=0;leg({perfect:true,full:true});e.kb=0;
    check(!e.legWear,'no wear while kneeling');
    run(2.1);const up=e.x;run(.5);
    check(!e.kneel&&e.x>up,'stands and advances '+kind);
    leg({perfect:true,full:true});leg({perfect:true,full:true});
    check(!e.kneel,'recovery window '+kind);
    enemies=[];boulders=[];boss=null;
  }
  // Warg reactions: lodged shaft, slowdown, roll, thrown rider, sliding death.
  const wolf=()=>{wargs=[];enemies=[];spawnWarg();const g=wargs[0];g.x=600;g.hp=g.max=9999;return g};
  // Nothing drawn for these enemies may sample the retired painted art.
  const noPaint=(label,fn)=>{
    const real=ctx.drawImage;let painted=0,drawn=0;
    ctx.drawImage=function(im,...args){drawn++;if(im===SPR||im===roundShield||Object.values(FC).includes(im))painted++;return real.call(this,im,...args)};
    fn();delete ctx.drawImage;check(drawn>5&&!painted,label+' art');
  };
  check(!$('artStyle')&&!roundShield.src&&!rangerSheet.src&&!rangerHead.src,'painted mode retired');
  wolf();noPaint('warg',drawWargs);
  // Held weapons stay hittable from grip to tip.
  wargs=[];
  for(const kind of ['ogre','ogreking','skel','skshield','necro','lich']){
    enemies=[];spawn(kind);const e=enemies[0];e.x=600;e.R=rig(e.keys,e.x,GROUND,enemyPose(e),e.T.k,1,e.miss);if(e.shield)e.sh=shieldGeo(e);
    check(e.R.i.club,kind+' weapon');
    noPaint(kind,()=>{drawEnemy(e);if(e.shield)drawDebris({b:{position:{x:600,y:500},angle:0},round:true,w:36,h:37,wear:0,stuck:[],age:0})});
    const p=SJ[e.keys.club];
    for(const t of [.15,.5,.85])check(solid(e.keys.club,p.pv[0]+(p.end[0]-p.pv[0])*t,p.pv[1]+(p.end[1]-p.pv[1])*t),kind+' weapon mask '+t);
  }
  enemies=[];
  let g=wolf();
  hitWargs({...arrow,x:g.x,y:GROUND-55});
  check(g.stuck.length===1&&g.slowT>0&&g.st==='run'&&g.rider,'light warg hit');
  draw();
  hitWargs({...arrow,x:g.x,y:GROUND-20,full:true});
  check(g.st==='tumble'&&!g.rider&&enemies[0]?.air,'warg trips and throws rider');
  const tripX=g.x;run(.35);draw();
  check(g.x>tripX+30,'roll keeps momentum');
  run(1.1);check(g.st==='run','warg recovers');
  hitWargs({...arrow,x:g.x,y:GROUND-20,full:true});
  check(g.st==='run','no chained trips');
  check(!enemies[0].air&&!enemies[0].cy,'rider lands');
  g=wolf();hitWargs({...arrow,x:g.x+4,y:GROUND-100});
  check(!g.rider&&!enemies.length||enemies.every(e=>e.gone),'rider shot down');
  g=wolf();g.hp=1;const deathX=g.x;hitWargs({...arrow,x:g.x,y:GROUND-55});
  run(.3);draw();check(g.st==='dead'&&g.x>deathX+15,'death slide');
  g=wolf();detonateArrow({...arrow,kind:'blast',x:g.x+30,y:GROUND,br:90,bf:.7});
  check(g.st==='tumble','blast trips warg');
  g=wolf();g.x=WX-80;hitWargs({...arrow,x:g.x,y:GROUND-20,full:true});run(1.5);
  check(g.x<=WX-68&&g.st!=='tumble','stops at wall');
  // Every ground attacker crosses the bridge, reaches the gate and hurts it.
  const oldHp=S.hp,oldMax=S.maxHp,oldSpikes=S.spikeLv,oldCat=S.cat,oldCrew=comps.map(c=>c.hurt);
  S.spikeLv=0;S.maxHp=1e6;toSpawn=0;spawnQ=[];
  for(const kind of ['zombie','runner','brute','ogre','climber','digger','ram','warg']){
    enemies=[];rams=[];wargs=[];arrows=[];S.hp=1e6;spawn(kind);
    const m=(kind==='ram'?rams:kind==='warg'?wargs:enemies)[0];m.x=MOAT_L-90;m.hp=m.max=1e7;m.aff=null;
    let contact=0;
    for(let i=0;i<900&&S.hp===1e6;i++){comps.forEach(c=>c.hurt=9);m.hp=1e7;update(1/30);contact=Math.max(contact,m.x)}
    check(S.hp<1e6&&contact>MOAT_L+100&&contact<WX,kind+' crosses bridge to gate '+contact);
  }
  // A fighter at the back of the road is hit where it is drawn, head included.
  for(const lane of [0,-20]){
    enemies=[];arrows=[];spawn('zombie');const e=enemies[0];Object.assign(e,{x:600,lane,hp:1e6,max:1e6});update(1/60);
    const head=e.R.i.head,m=SJ[head.key],before=e.hp;
    hitTest({...arrow,...l2w(head,e.T.k,m.w*.5,m.h*.5)});
    check(e.hp<before,'head hit in lane '+lane);
  }
  // Stakes only hurt where they are drawn, before the bridge.
  S.spikeLv=1;
  for(const [x,hurts] of [[(SPK_L+SPK_R)/2,true],[MOAT_L+60,false]]){
    enemies=[];spawn('brute');const e=enemies[0];Object.assign(e,{x,aff:null,hp:1e6,max:1e6});comps.forEach(c=>c.hurt=9);
    update(1/60);check((e.hp<1e6)===hurts,'stakes at '+x);
  }
  S.spikeLv=0;
  enemies=[];rams=[];wargs=[];arrows=[];mounds=[];
  for(let i=0;i<20;i++)spawnMound();
  check(mounds.every(m=>m.ex<MOAT_L-25),'mounds surface before the moat');
  mounds=[];rocks=[];S.cat=1;catCd=0;spawn('brute');enemies[0].x=800;enemies[0].hp=1e7;draw();
  siegeUpdate(1/60,enemies);
  check(rocks.length===1&&rocks[0].y<GROUND-wallH(),'catapult fires from the wall top');
  rocks=[];S.cat=oldCat;S.spikeLv=oldSpikes;S.maxHp=oldMax;S.hp=oldHp;comps.forEach((c,i)=>c.hurt=oldCrew[i]);
  wargs=[];enemies=[];Math.random=random;
  return 'reactions passed';
};
window.simTouch=()=>{
  const check=(ok,label)=>{if(!ok)throw Error(label)};
  metrics={shots:0,arrows:0,power:0,blast:0,splash:0};
  startWave();toSpawn=0;spawnQ=[];draw();
  const send=(type,x,y,id=1,kind='touch')=>cv.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:kind,clientX:x,clientY:y,bubbles:true}));
  // Drag from the anchor, wait for a full draw, then lift the finger.
  const shoot=(dx,dy,back)=>{
    arrows=[];playerCd=0;
    send('pointerdown',300,200);
    check(aim.on&&aim.drag,'touch starts a drag');
    send('pointermove',300+dx/2,200+dy/2);send('pointermove',300+dx,200+dy);draw();
    if(back)send('pointermove',303,201);
    aim.t0=performance.now()-heroDraw()-40;
    send('pointerup',300+dx,200+dy);
    const a=arrows[0];return a&&{angle:Math.atan2(a.vy,a.vx),full:a.full,perfect:a.perfect};
  };
  const near=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))<.02;
  dragAim=true;
  const sling=shoot(100,-30);
  check(near(sling.angle,Math.atan2(30,-100))&&sling.full&&sling.perfect,'slingshot');
  check(near(shoot(-100,30).angle,Math.atan2(30,-100)),'push toward target');
  check(Math.cos(shoot(5,120).angle)<0,'shots always travel left');
  check(!shoot(100,-30,true)&&!aim.on,'return to anchor cancels');
  check(!shoot(5,4),'tap does not fire');
  // A second finger must not move the aim or loose the arrow.
  arrows=[];send('pointerdown',300,200);send('pointermove',400,170);
  const held=aim.drag.angle;
  send('pointerdown',100,100,2);send('pointermove',90,300,2);send('pointerup',90,300,2);
  check(aim.on&&aim.drag.angle===held&&!arrows.length,'second finger ignored');
  // A small roll while lifting is discarded.
  aim.drag.trail=[[performance.now()-50,held],[performance.now(),held]];
  send('pointermove',400,172);send('pointerup',400,172);
  check(near(Math.atan2(arrows[0].vy,arrows[0].vx),held)&&Math.abs(lastAim-held)<1e-9,'finger lift settles');
  send('pointerdown',300,200);send('pointercancel',300,200);check(!aim.on,'cancel');
  // Mouse, and the optional direct mode, still aim at the pointed spot.
  for(const [kind,mode] of [['mouse',true],['touch',false]]){
    dragAim=mode;arrows=[];playerCd=0;
    send('pointerdown',300,300,1,kind);check(aim.on&&!aim.drag,'direct '+kind);
    const p=playerPos(),want=Math.atan2(aim.y-p.y,aim.x-p.x);draw();
    send('pointerup',300,300,1,kind);
    check(near(Math.atan2(arrows[0].vy,arrows[0].vx),want),'direct angle '+kind);
  }
  // The held mark must be the part that is really struck, on moving targets too.
  dragAim=true;S.wave=15;S.cLv=5;camZ=null;const random=Math.random;let hits=0,total=0;const missed=[];
  // Front, middle and back lanes, each at a different frame rate.
  for(const [lane,fps] of [[0,60],[-10,30],[-20,120]])for(const kind of ['zombie','grunt','skel','brute','ogre'])for(const part of ['head','torso','leg'])for(const x of [420,560,700,840,980]){
    enemies=[];arrows=[];rags=[];playerCd=0;Math.random=()=>.6;
    spawn(kind);const e=enemies[0];Object.assign(e,{x,hp:9999,max:9999,sidearm:null,gear:null,lane});frameDt=1/fps;update(1/fps);draw();
    const want=leadMark(aimMarks().find(m=>m.part===part)).angle;
    send('pointerdown',300,200);send('pointermove',300-150*Math.cos(want+.003),200-150*Math.sin(want+.003));draw();
    check(aim.drag.mark?.e===e,'mark holds '+kind);
    const real=foresee(aim.drag.mark),claim=real?partName(real):'none';aim.t0=performance.now()-heroDraw()-40;
    window.struck=null;aim.drag.trail=[];aim.drag.trail.push([0,aim.drag.raw]);
    send('pointerup',0,0);
    for(let i=0;i<fps*3&&!struck&&arrows.length;i++)update(1/fps);
    total++;const got=struck?partName(struck):enemies[0].disarmed||enemies[0].miss.has('club')?'武器':'none';
    if(got===claim)hits++;else missed.push([kind,x,claim,struck].join(' '));
  }
  Math.random=random;
  // A distant direction is left alone: no automatic aiming.
  enemies=[];spawn('zombie');enemies[0].x=700;update(1/60);draw();
  send('pointerdown',300,200);send('pointermove',400,240);draw();
  check(!aim.drag.mark&&near(aim.drag.angle,aim.drag.raw),'no snap from afar');send('pointercancel',0,0);
  check(hits/total>=.97,'reticle accuracy '+hits+'/'+total+' '+missed);
  return 'Touch checks passed, reticle '+hits+'/'+total+(missed.length?' ('+missed+')':'');
};
window.simFlow=()=>{
  const check=(ok,label)=>{if(!ok)throw Error(label)},near=(a,b)=>Math.abs(a-b)<1e-6;
  const keys=['wave','gold','floors','dmgLvl','kills','wallLv','spikeLv','cLv','bal','cat'];
  const clean=label=>{
    const f=fresh();for(const k of keys)check(S[k]===(k==='gold'?f.gold+40*ML('gold'):k==='wave'?(expertMode?0:1):f[k]),label+' '+k);
    check(!S.crew.length&&!S.sup.length&&!S.relic&&!S.won&&!S.paid&&!Object.keys(S.perks).length&&!Object.keys(S.curse).length&&!Object.keys(S.sk).some(k=>S.sk[k]),label+' upgrades');
    check(!kit().owned.length&&hero().lv===1&&near(S.hp,S.maxHp),label+' hero');
    check(!enemies.length&&!arrows.length&&!over&&!victory&&!endless&&!$('over').classList.contains('on'),label+' field');
  };
  const dirty=()=>{
    Object.assign(S,{wave:9,gold:900,dmgLvl:3,kills:80,perks:{heavy:2},curse:{iron:1},relic:'bow'});
    S.sk.blast=3;hero().lv=12;equipLegend('phoenix');spawn('zombie');inBreak=false;
  };
  sprOk=false;titleUi();check($('newBtn').disabled&&$('contBtn').disabled,'title waits for characters');
  sprOk=true;titleReady();check(!$('newBtn').disabled&&$('newBtn').textContent==='新的守城','title ready');
  META={glory:0,total:0,lv:{},unl:[],best:0,runs:0,wins:0};
  for(const expert of [true,false]){
    expertMode=expert;newRun();botCards();dirty();S.hp=0;update(1/60);
    check(over&&$('cont').hidden&&$('over').classList.contains('on')&&!loadSave(),'defeat');
    $('again').click();clean('again '+expert);
  }
  dirty();S.hp=0;update(1/60);$('toTitle').click();
  check(intro&&$('contBtn').hidden,'title after defeat');
  intro=false;$('intro').hidden=true;
  // First-run rewards through the campaign: relic early, no curses or events.
  expertMode=false;newRun();
  const seen={};
  for(let w=1;w<15;w++){
    S.wave=w;inBreak=true;nightEnd();seen[w]=[];
    for(let n=0;cardOpen&&n<9;n++){seen[w].push(cardMode);pickCard(cardChoices[0])}
  }
  check(seen[6].includes('relic')&&unlocked(6),'relic after wave 6');
  check(!Object.values(seen).flat().some(m=>m==='curse'||m==='event'),'no curse or event in campaign');
  // Winning at 15 leads on to the extended campaign, paid once.
  const runs=META.runs,wins=META.wins;S.bossKills=3;S.wave=15;META.glory=0;S.paid=0;
  nightEnd();botCards();
  check(victory&&META.glory===125&&META.wins===wins+1&&$('cont').textContent.includes('16～30'),'victory at 15');
  $('cont').click();botCards();setMenu(false);inBreak=true;saveGame();continueRun();
  check(endless&&!over&&S.won,'extended save');startWave();
  check(S.wave===16&&spawnQ.length>20,'wave 16');
  S.wave=18;S.hp=0;update(1/60);
  check(META.glory===134&&META.runs===runs+1,'glory paid once '+META.glory);
  // Saves written by the 30-wave version still open and play on.
  for(const w of [5,14,20,30]){
    const old=fresh();Object.assign(old,{wave:w,gold:300,relic:'bow',curse:{iron:1}});lsSet(SAVE_K,{S:old,t:0});
    continueRun();check(S.wave===w&&S.gold===300&&endless===(w>=15)&&inBreak&&!over,'old save '+w);
    startWave();check(S.wave===w+1&&spawnQ.length>5,'old save resumes '+w);
  }
  expertMode=false;S=fresh();S.wave=29;endless=true;inBreak=true;startWave();
  check(bossQ.length===3,'last battle');S.bossKills=9;inBreak=true;nightEnd();botCards();
  check(victory&&$('cont').textContent.includes('無盡'),'victory at 30');
  return 'Flow checks passed';
};
window.simStart=guided=>{
  intro=false;$('intro').hidden=true;expertMode=!guided;newRun();
  if(guided){S.wave=0;inBreak=true;toSpawn=0;spawnQ=[];bossQ=[];bossPending=false}
};
window.simHasCards=()=>cardOpen;
window.simPrepare=()=>{botCards();if(!S.wave)update(.01);else botShop();setMenu(false)};
let metrics;
window.simWave=acc=>{
  if(!canPrep())throw Error('Expected preparation phase');
  metrics={shots:0,arrows:0,power:0,blast:0,splash:0};
  const result=botNight(acc);
  if((S.wave===NIGHTS||S.wave===FINALE)&&cardMode==='loot'&&cardOpen)botCards();
  return {...result,...metrics,victory,over,mastery:mastery(),loot:kit().owned.length,blastLv:S.sk.blast};
};
function release(){""",
        "function hitEnemy(a,e,inst,lx,ly){": "function hitEnemy(a,e,inst,lx,ly){if(a.owner==='p')window.struck??=inst;",
        "a.blasted=1;": "a.blasted=1;if(a.owner==='p')metrics.blast++;",
        "o.hp-=dd;o.flash=.08;o.burn=": "if(player)metrics.splash++;o.hp-=dd;o.flash=.08;o.burn=",
        "  if(activePath('chain')&&S.shots%4===0)rainVolley();": """
  metrics.shots++;metrics.arrows+=n;
  for(let i=arrows.length-n;i<arrows.length;i++)metrics.power+=arrows[i].dmg;
  if(activePath('chain')&&S.shots%4===0){rainVolley();metrics.arrows+=9}""",
    }
    for anchor, replacement in hooks.items():
        if html.count(anchor) != 1:
            raise RuntimeError(f"Check simulation hook {anchor!r}")
        html = html.replace(anchor, replacement)
    return html.replace("requestAnimationFrame(loop);", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("error", type=float, default=.04, nargs="?")
    parser.add_argument("--builds", action="store_true", help="Check specialization, loot and saves")
    parser.add_argument("--progression", action="store_true", help="Check upgrade previews and reinforcement counts")
    parser.add_argument("--reactions", action="store_true", help="Check humanoid reactions instead of campaign waves")
    parser.add_argument("--touch", action="store_true", help="Check drag aiming and pointer handling")
    parser.add_argument("--flow", action="store_true", help="Check defeat, restart, victory and old saves")
    parser.add_argument("--guided", action="store_true", help="Play waves with first-run guidance instead of everything unlocked")
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--waves", type=int, choices=range(1, 41), default=30)
    parser.add_argument("--matter", type=Path, default=next(
        (p for p in (ROOT / MATTER, TOOLS / MATTER, ROOT.parent / "tower-runtime" / MATTER)
         if p.is_file()), ROOT / MATTER))
    args = parser.parse_args()
    if not args.matter.is_file():
        parser.error("Install matter-js@0.19.0 or provide --matter PATH")
    html = test_page()

    def serve(route):
        url = route.request.url
        if url == ORIGIN:
            return route.fulfill(body=html, content_type="text/html")
        if url.endswith("/matter.min.js"):
            return route.fulfill(path=args.matter, content_type="application/javascript")
        path = (ROOT / urlparse(url).path.lstrip("/")).resolve()
        if url.startswith(ORIGIN) and path.is_relative_to(ROOT) and path.suffix in (".jpg", ".png", ".webp", ".svg"):
            return route.fulfill(path=path)
        return route.abort()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"))
        page = browser.new_page(viewport={"width": 1000, "height": 460})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", serve)
        page.add_init_script(f"let seed={args.seed};Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)")
        page.goto(ORIGIN)
        try:
            page.wait_for_function("window.simReady && simReady()", timeout=20000)
        except Exception:
            raise RuntimeError(errors or "Page did not finish loading")
        page.evaluate("guided=>simStart(guided)", args.guided)
        if not args.guided:
            page.wait_for_function("simHasCards()")
        if args.flow or args.builds or args.reactions or args.progression or args.touch:
            page.evaluate("simPrepare()")
            print(page.evaluate("simFlow()" if args.flow else "simBuilds()" if args.builds else "simProgress()" if args.progression else "simTouch()" if args.touch else "simReactions()"))
            if errors:
                raise RuntimeError(errors)
            browser.close()
            return
        for wave in range(1, args.waves + 1):
            page.evaluate("simPrepare()")
            result = page.evaluate("acc=>simWave(acc)", args.error)
            print(json.dumps(result), flush=True)
            if errors or result["left"] or result["n"] != wave:
                raise RuntimeError(errors or result)
            if result["victory"] and wave < args.waves:
                page.evaluate("document.getElementById('cont').click()")
            elif result["over"]:
                break
        browser.close()


if __name__ == "__main__":
    main()
