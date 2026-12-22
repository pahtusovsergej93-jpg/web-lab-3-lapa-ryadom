const $ = s => document.querySelector(s);
const user = document.body.dataset.user;
const params = new URLSearchParams(location.search);
const catalog = {};
for (const el of document.querySelectorAll('#catalog div')) {
  catalog[el.dataset.key] = {...el.dataset, description:el.textContent};
}
let timer;
function notify(text) {
  $('#notice').textContent=text;
  $('#notice').hidden=false;
  clearTimeout(timer);
  timer=setTimeout(()=>$('#notice').hidden=true,4500);
}
async function api(task,data,method=data?'POST':'GET') {
  const csrf=document.cookie.split('; ').find(x=>x.startsWith('vet3csrf='))?.split('=')[1];
  const response=await fetch('/api/'+task,{method,headers:{'X-CSRFToken':csrf,'Content-Type':'application/json'},body:JSON.stringify(data)});
  if(!response.headers.get('content-type')?.includes('application/json')) throw Error('Обновите страницу и повторите попытку.');
  const result=await response.json();
  if(!response.ok) throw Error(result.error);
  return result;
}
window.addEventListener('unhandledrejection',event=>notify(event.reason.message));
$('#burger').onclick=()=>$('#burger').setAttribute('aria-expanded',$('#menu').classList.toggle('open'));
document.onkeydown=e=>{if(e.key==='Escape' && $('#menu').classList.contains('open')) $('#burger').click()};

const slides=[...document.querySelectorAll('figure')];
let index=0;
function slide(delta) {
  index=(index+delta+slides.length)%slides.length;
  slides.forEach((s,i)=>s.hidden=i!==index);
  $('#dots').textContent=slides.map((_,i)=>i===index?'✦':'·').join('');
}
if(slides.length){slide(0);$('#prev').onclick=()=>slide(-1);$('#next').onclick=()=>slide(1)}

function line(parent,text) {
  const p=document.createElement('p');
  p.textContent=text;
  $(parent).append(p);
  return p;
}
let cart={};
const key='vet-cart-'+(user||'guest');
function draw() {
  localStorage.setItem(key,JSON.stringify(cart));
  $('#count').textContent=Object.values(cart).reduce((a,b)=>a+b,0);
  if(!$('#cart')) return;
  $('#cart').replaceChildren();
  let total=0;
  for(const [id,n] of Object.entries(cart)){
    const p=catalog[id];
    total+=n*p.price;
    const row=line('#cart',p.name+' · '+n+' × '+p.price+' ₽');
    row.className='row';
    for(const [label,delta] of [['−',-1],['+',1],['Удалить',-n]]){
      const b=document.createElement('button');
      b.textContent=label;
      b.onclick=()=>change(id,delta);
      row.append(b);
    }
  }
  line('#cart',Object.keys(cart).length?'Итого '+total+' ₽':'Пока нет выбранных услуг.');
}
let busy=false;
async function change(id,delta){
  await ready; if(busy||!catalog[id]) return;
  const next={...cart};
  next[id]=(next[id]||0)+delta;
  if(next[id]>10) return notify('Максимум 10 процедур каждого вида.');
  if(next[id]<=0) delete next[id];
  busy=true;
  try {
    await api('cart',{cart:next});
    cart=next;
    draw();
    if(delta>0) notify('Услуга добавлена в корзину');
  } finally {busy=false}
}
function show(id) {
  if(!catalog[id]) return;
  const p=catalog[id];
  $('dialog h2').textContent=p.name;
  $('dialog p').textContent=p.description+' Стоимость — '+p.price+' ₽.';
  $('#buy').onclick=()=>{$('dialog').close();change(id,1)};
  $('dialog').showModal();
  api('view',{id});
}
$('#close').onclick=()=>$('dialog').close();
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>show(b.dataset.view));
if($('#search')) $('#search').onsubmit=async e=>{
  e.preventDefault();
  const result=await api('search?q='+encodeURIComponent($('#query').value));
  document.querySelectorAll('.card').forEach(c=>c.hidden=!result.ids.includes(Number(c.dataset.id)));
  $('#results').textContent='Найдено услуг — '+result.ids.length;
};

function input(prefix,name,title,type='text',extra=''){
  const id=prefix+'-'+name;
  return '<label for="'+id+'">'+title+' *</label><input id="'+id+'" name="'+name+'" type="'+type+'" '+extra+' required>';
}
function form(id,title,fields,submit){
  if(!$('#'+id)) return;
  $('#'+id).innerHTML='<form method="post" action="/api/'+id+'"><h3>'+title+'</h3>'+fields+'<button>'+submit+'</button></form>';
}
function identity(id){
  return input(id,'username','Имя','text','minlength="3" maxlength="80"')+input(id,'email','Почта','email','maxlength="150" autocomplete="username"');
}
function passwords(id){
  return input(id,'password','Новый пароль','password','minlength="8" maxlength="128" autocomplete="new-password"')+
    input(id,'password_confirm','Повторите пароль','password','minlength="8" autocomplete="new-password"');
}
const consent='<a target="_blank" rel="noopener" href="/static/privacy.txt">Согласие на обработку данных</a>';
form('login','Вход',input('login','email','Почта','email','autocomplete="username"')+input('login','password','Пароль','password','autocomplete="current-password"')+
 '<label for="remember"><input id="remember" name="remember" type="checkbox">Запомнить меня</label><br>','Войти');
form('register','Регистрация',identity('register')+passwords('register')+input('register','terms',consent,'checkbox')+'<br>','Создать аккаунт');
form('profile','Профиль',identity('profile'),'Сохранить');
form('password','Смена пароля',input('password','old','Текущий пароль','password','autocomplete="current-password"')+passwords('password'),'Сменить пароль');
form('feedback','Отзыв',identity('feedback')+
 '<label for="subject">Тема *</label><select required name="subject" id="subject"><option>Приём</option><option>Диагностика</option><option>Обслуживание</option></select>'+
 input('feedback','rating','Оценка от 1 до 5','number','min="1" max="5"')+
 '<label for="message">Сообщение *</label><textarea rows="5" name="message" minlength="10" maxlength="2000" id="message" required></textarea>'+
 input('feedback','privacy',consent,'checkbox')+'<br>','Отправить отзыв');

async function init(){
  const profile=user?await api('profile'):null;
  const guest=JSON.parse(localStorage.getItem('vet-cart-guest')||'{}');
  cart={...profile?.cart};
  for(const [id,n] of Object.entries(guest)) cart[id]=Math.min(10,(cart[id]||0)+n);
  for(const id of Object.keys(cart)) if(!catalog[id]) delete cart[id];
  if(Object.keys(guest).length || JSON.stringify(cart)!==JSON.stringify(profile?.cart||{})){
    await api('cart',{cart});
    if(user) localStorage.removeItem('vet-cart-guest');
  }
  draw();
  if($('#add')){
    $('#add').onclick=()=>change($('#pick').value,1);
    $('#doctor') && ($('#doctor').selectedIndex=Number(params.get('doctor'))||0);
  }
  if($('#search')) show(params.get('id'));
  if(!profile) return;
  for(const id of ['profile','feedback']){
    if(!$('#'+id)) continue;
    $('#'+id+'-username').value=profile.name;
    $('#'+id+'-email').value=profile.email;
    if(id==='feedback') $('#feedback-username').readOnly=$('#feedback-email').readOnly=true;
  }
  if(!$('#history')) return;
  for(const o of profile.orders) line('#orders',o.day+' · '+o.pet+' · '+o.doctor+' · '+o.services+' · '+o.total+' ₽ · '+(o.confirmed?'Подтверждена':'Ожидает подтверждения'));
  if(!profile.orders.length) line('#orders','Заявок пока нет.');
  for(const f of (await api('feedback')).items) line('#reviews',f.rating+'/5 · '+f.message+' · '+({new:'Новый',in_progress:'На проверке',resolved:'Опубликован'})[f.status]);
  line('#history','Поиск — '+(profile.search.join(', ')||'пусто'));
  line('#history','Просмотренные услуги — '+(profile.recent.join(', ')||'пусто'));
  for(const a of profile.actions) line('#history',new Date(a.created_at).toLocaleString('ru')+' · '+a.action);
}
if($('#logout')) $('#logout').onclick=async()=>{await api('logout',{});localStorage.removeItem(key);location.href='/'};
for(const f of document.querySelectorAll('form[method="post"]')){
  f.onsubmit=async e=>{
    e.preventDefault();
    await ready; const task=f.action.split('/').pop();
    const data=Object.fromEntries(new FormData(f));
    if('password_confirm' in data && data.password!==data.password_confirm) return notify('Пароли не совпадают');
    if(task==='order'&&!Object.keys(cart).length) return notify('Добавьте услугу в корзину');
    await api(task,data,task==='profile'?'PUT':'POST');
    sessionStorage.setItem('status',({order:'Заявка отправлена',feedback:'Отзыв на проверке',password:'Пароль изменён',profile:'Профиль сохранён'})[task]||'Вы вошли в кабинет');
    location.href=params.has('booking')?'/booking/':'/account/';
  };
}
if(sessionStorage.status){notify(sessionStorage.status);sessionStorage.removeItem('status')}
const ready=init();

