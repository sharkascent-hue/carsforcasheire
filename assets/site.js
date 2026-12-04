/* ===== Business contact details: fill these in =====
   Anything left blank is simply hidden on the site. */
const CONFIG = {
  phone: "",          // as you want it shown, e.g. "087 123 4567"
  whatsapp: "",       // country code, no plus or spaces, e.g. "353871234567"
  email: "",          // e.g. "info@yourdomain.ie"
  // Web3Forms access key: quote requests are emailed to the address it was created for
  web3formsKey: ""
};
/* ==================================================== */

const COUNTIES = ["Carlow","Cavan","Clare","Cork","Donegal","Dublin","Galway","Kerry","Kildare","Kilkenny","Laois","Leitrim","Limerick","Longford","Louth","Mayo","Meath","Monaghan","Offaly","Roscommon","Sligo","Tipperary","Waterford","Westmeath","Wexford","Wicklow"];

(function(){
  const $ = (s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
  $('#yr').textContent = new Date().getFullYear();

  // Intro screen: remove it once it has lifted away, or straight away if tapped
  const sp=$('#splash');
  if(sp&&document.documentElement.classList.contains('splash')){
    const done=()=>{document.documentElement.classList.remove('lock');sp.remove()};
    sp.addEventListener('animationend',e=>{if(e.animationName==='splashOut')done()});
    sp.addEventListener('click',()=>{sp.style.animation='splashOut .45s cubic-bezier(.7,0,.25,1) forwards'});
    setTimeout(()=>{if(sp.isConnected)done()},4000);
  }

  // Contact wiring: show call/WhatsApp/email only when filled in
  const show = sel => $$(sel).forEach(e=>e.hidden=false);
  const tel = CONFIG.phone.replace(/[^\d+]/g,'');
  if (tel){
    $$('.js-call').forEach(a=>{a.hidden=false;a.href='tel:'+tel});
    $$('.js-noc').forEach(a=>a.hidden=true);
    $$('.js-phone-text').forEach(s=>s.textContent=CONFIG.phone);
    $$('.js-call-plain').forEach(a=>{a.href='tel:'+tel;a.textContent=CONFIG.phone});
    show('.js-call-li, .js-call-card');
    const mb=$('#mbar'); if(mb){mb.classList.add('has-phone'); document.body.classList.add('with-bar');}
  }
  if (CONFIG.whatsapp){
    $$('.js-wa, .js-wa-plain').forEach(a=>{a.hidden=false;a.href='https://wa.me/'+CONFIG.whatsapp;a.target='_blank';a.rel='noopener'});
    show('.js-wa-li, .js-wa-card');
  }
  if (tel||CONFIG.whatsapp) show('.js-talk');
  if (CONFIG.email){
    $$('.js-mail').forEach(m=>{m.href='mailto:'+CONFIG.email;m.textContent=CONFIG.email});
    show('.js-mail-li, .js-mail-card');
  }

  // Mark current page in nav
  const here=location.pathname;
  $$('.links a:not(.btn), footer a').forEach(a=>{if(a.getAttribute('href')===here&&here!=='/')a.setAttribute('aria-current','page')});

  // Sticky header shadow
  const nav=$('#nav'); const onScroll=()=>nav.classList.toggle('scrolled',scrollY>8); addEventListener('scroll',onScroll,{passive:true}); onScroll();

  // Mobile menu
  const mb=$('#menuBtn'), links=$('#links');
  mb.addEventListener('click',()=>{const o=links.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
  links.addEventListener('click',e=>{if(e.target.closest('a')){links.classList.remove('open');mb.setAttribute('aria-expanded',false)}});

  // Reveal on scroll
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
  $$('.reveal').forEach(el=>io.observe(el));

  if(document.getElementById('qform')){
  // Years
  const ys=$('#year'), now=new Date().getFullYear();
  for(let y=now+1;y>=now-40;y--){const o=document.createElement('option');o.textContent=y;ys.appendChild(o)}
  const o=document.createElement('option');o.textContent='Older';ys.appendChild(o);
  const cs=$('#county'); COUNTIES.forEach(c=>{const o=document.createElement('option');o.textContent=c;cs.appendChild(o)});

  // Multi-step form
  const form=$('#qform'), panes=$$('.pane',form), bars=$$('.steps-bar i');
  let step=1;
  const show=n=>{step=n;panes.forEach(p=>p.classList.toggle('on',+p.dataset.step===n));bars.forEach((b,i)=>b.classList.toggle('on',i<n));const q=$('#quote'),t=q.getBoundingClientRect().top;if(t<0)scrollTo({top:scrollY+t-90,behavior:'smooth'});};
  const check=pane=>{
    let ok=true;
    $$('[required]',pane).forEach(inp=>{
      let v=inp.value.trim(), good=!!v;
      if(inp.id==='phone') good=v.replace(/\D/g,'').length>=7;
      inp.closest('.field').classList.toggle('bad',!good);
      if(!good&&ok){inp.focus();ok=false}
    });
    return ok;
  };
  form.addEventListener('input',e=>{const f=e.target.closest('.field');if(f)f.classList.remove('bad')});
  $$('[data-next]',form).forEach(b=>b.addEventListener('click',()=>{if(check(panes[step-1]))show(step+1)}));
  $$('[data-back]',form).forEach(b=>b.addEventListener('click',()=>show(step-1)));

  form.addEventListener('submit',async e=>{
    e.preventDefault();
    if(!check(panes[2]))return;
    const d=Object.fromEntries(new FormData(form));
    d.reg=(d.reg||'').toUpperCase().trim();
    const car=[d.make,d.model].filter(Boolean).join(' ');
    const lines=[
      'New car quote request',
      '',
      'Type: '+d.type,
      d.reg?'Registration: '+d.reg:'',
      'Make / model: '+car,
      'Year: '+d.year+(d.mileage?'   Mileage: '+d.mileage:''),
      'Fuel: '+d.fuel+'   Gearbox: '+d.gearbox,
      'Condition: '+d.condition,
      'NCT: '+d.nct,
      'Finance outstanding: '+d.finance,
      'Service history: '+d.service,
      d.notes?'Notes: '+d.notes:'',
      '',
      'Name: '+d.name,
      'Phone: '+d.phone,
      'County: '+d.county+(d.town?'   Town / Eircode: '+d.town:'')
    ].filter((l,i,a)=>l!==''||a[i-1]!=='');
    const msg=lines.join('\n');
    const btn=form.querySelector('[type=submit]'); btn.disabled=true; btn.textContent='Sending…';
    let sent=false;
    const subject='Car quote: '+car+' ('+d.year+')'+(d.reg?' '+d.reg:'');
    if(CONFIG.web3formsKey){
      try{
        // FormData is a "simple" request (no CORS preflight), the format Web3Forms documents
        const fd=new FormData();
        Object.entries({access_key:CONFIG.web3formsKey,subject:subject,from_name:'Cash For Cars Eire website',
            name:d.name,phone:d.phone,county:d.county,town_or_eircode:d.town||'',vehicle_type:d.type,registration:d.reg,make:d.make,model:d.model||'',
            year:d.year,mileage:d.mileage||'',fuel:d.fuel,gearbox:d.gearbox,condition:d.condition,nct:d.nct,finance_outstanding:d.finance,
            service_history:d.service,notes:d.notes||'',message:msg}).forEach(([k,v])=>fd.append(k,v));
        const r=await fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Accept':'application/json'},body:fd});
        const j=await r.json().catch(()=>({}));
        sent=r.ok&&j.success!==false;
      }catch(_){}
    }
    const mailto=CONFIG.email?'mailto:'+CONFIG.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(msg):'';
    const waLink=CONFIG.whatsapp?'https://wa.me/'+CONFIG.whatsapp+'?text='+encodeURIComponent(msg):'';
    if(!sent&&mailto){ location.href=mailto; }
    else if(!sent&&waLink){ window.open(waLink,'_blank'); }
    const first=d.name.split(' ')[0];
    const dm=$('#doneMsg');
    if(sent){ dm.textContent='Thanks '+first+'. We\'ll call you on '+d.phone+' shortly with your valuation for your '+(d.make||'car')+'.'; }
    else if(!mailto&&!waLink){
      dm.previousElementSibling.textContent='Sorry, that didn\'t send';
      dm.textContent='We couldn\'t send your details just now. Please try again in a few minutes.';
    }
    else {
      dm.textContent='';
      const p1=document.createElement('span');
      p1.textContent=mailto?'Thanks '+first+'. Your email app should now open with your car details filled in. Just press send':'Thanks '+first+'. WhatsApp should now open with your car details filled in. Just press send and we\'ll call you on '+d.phone+' with your valuation.';
      dm.appendChild(p1);
      const box=document.createElement('span'); box.className='done-actions';
      if(mailto){ const a=document.createElement('a'); a.className='btn'; a.href=mailto; a.textContent='Open email again'; box.appendChild(a); }
      if(waLink){ const a=document.createElement('a'); a.className='btn ghost'; a.href=waLink; a.target='_blank'; a.rel='noopener'; a.textContent='Or send on WhatsApp'; box.appendChild(a); }
      dm.appendChild(box);
      if(CONFIG.email){ const n=document.createElement('small'); n.className='done-note'; n.innerHTML='Email didn\'t open? Email us at <a href="mailto:'+CONFIG.email+'">'+CONFIG.email+'</a>'; dm.appendChild(n); }
    }
    show(4);
    btn.disabled=false; btn.textContent='Get my quote';
  });
  }
})();
