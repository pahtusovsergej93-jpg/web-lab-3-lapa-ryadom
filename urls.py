from django.contrib import admin,auth
from django.urls import path
from django.http import JsonResponse
from django.shortcuts import render
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.utils.timezone import localdate
from django.views.decorators.csrf import ensure_csrf_cookie
from datetime import date
import json
from clinic.models import *

doctors=['Анна Соколова','Илья Волков','Мария Орлова']
def catalog():
    return Product.objects.filter(available=True).select_related('category')

@ensure_csrf_cookie
def page(r,section='home'):
    return render(r,'index.html',dict(section=section,products=catalog(),doctors=doctors,
        today=localdate().isoformat(),reviews=Feedback.objects.filter(status='resolved').select_related('user')[:10]))

def ok(**data): return JsonResponse(data)
def error(message,status=400): return JsonResponse({'error':message},status=status)
def log(r,event): Action.objects.create(user=r.user,action=event,page=r.path)

def api(r,task):
    try:
        with transaction.atomic():
            return handle(r,task)
    except IntegrityError:
        return error('Этот адрес уже занят.')
    except (ValueError,TypeError,ValidationError,AttributeError,OverflowError):
        return error('Проверьте значения полей.')

def handle(r,task):
    u=r.user
    method=r.method
    if method=='GET':
        if task=='search':
            q=r.GET.get('q','').strip()
            if not 1<=len(q)<=100: return error('Введите запрос до 100 символов.')
            r.session['search']=([q]+r.session.get('search',[]))[:10]
            return ok(ids=list(catalog().filter(Q(name__icontains=q)|Q(description__icontains=q)).values_list('id',flat=True)))
        if not u.is_authenticated: return error('Войдите в кабинет.',401)
        if task=='profile':
            return ok(name=u.first_name,email=u.email,cart=u.cart,
                orders=list(u.order_set.values()[:30]),actions=list(u.action_set.values()[:30]),
                search=r.session.get('search',[]),recent=r.session.get('recent',[]))
        if task=='feedback': return ok(items=list(u.feedback_set.values()))
        return error('Нет такого раздела.',404)
    if method!=('PUT' if task=='profile' else 'POST'): return error('Метод недоступен.',405)
    data=json.loads(r.body)
    def field(key): return data.get(key,'').strip()
    email=field('email').lower()
    password=data.get('password','')
    name=field('username')
    if task in ('register','profile','login'):
        validate_email(email)
        if len(email)>150: return error('Слишком длинный email.')
        if task!='login' and not 3<=len(name)<=80: return error('Имя от 3 до 80 символов.')
    if task in ('register','password'):
        if not isinstance(password,str) or not 8<=len(password)<=128 or password!=data.get('password_confirm'):
            return error('Пароли должны совпадать и содержать от 8 до 128 символов.')
    if task in ('register','login'):
        if u.is_authenticated: return error('Вы уже вошли.')
        if task=='register':
            if not data.get('terms'): return error('Нужно согласие на обработку данных.')
            u=User.objects.create_user(email,email,password,first_name=name)
        else:
            u=auth.authenticate(r,username=email,password=password)
            if not u: return error('Неверная почта или пароль.')
        auth.login(r,u)
        r.session.set_expiry(1209600 if data.get('remember') else 0)
        log(r,'Вход' if task=='login' else 'Регистрация')
        return ok()
    if task=='view':
        p=catalog().filter(id=int(data['id'] if 'id' in data else 0)).first()
        if p: r.session['recent']=([p.name]+r.session.get('recent',[]))[:8]
        return ok()
    if task=='cart':
        cart=data.get('cart',{})
        ids={str(i) for i in catalog().values_list('id',flat=True)}
        if not isinstance(cart,dict) or any(k not in ids or type(v)!=int or not 1<=v<=10 for k,v in cart.items()):
            return error('Проверьте услуги и количество.')
        r.session['cart']=cart
        if u.is_authenticated: u.cart=cart; u.save(update_fields=['cart'])
        return ok()
    if not u.is_authenticated: return error('Для этого действия войдите в кабинет.',401)
    if task=='logout':
        log(r,'Выход')
        auth.logout(r)
    elif task=='profile':
        u.first_name=name
        u.email=u.username=email
        u.save(update_fields=['first_name','email','username'])
        log(r,'Изменение профиля')
    elif task=='password':
        if not u.check_password(data.get('old','')): return error('Неверный текущий пароль.')
        u.set_password(password)
        u.save(update_fields=['password'])
        auth.update_session_auth_hash(r,u)
        log(r,'Смена пароля')
    elif task=='feedback':
        rating=int(field('rating'))
        if not (field('privacy') and 1<=rating<=5 and 10<=len(field('message'))<=2000 and 1<=len(field('subject'))<=80):
            return error('Укажите тему, оценку, согласие и сообщение от 10 до 2000 символов.')
        if name!=u.first_name or email!=u.email: return error('Проверьте имя и почту в профиле.')
        Feedback.objects.create(user=u,subject=field('subject'),message=field('message'),rating=rating)
        log(r,'Отправка отзыва')
    elif task=='order':
        u=User.objects.select_for_update().get(pk=u.pk)
        day=date.fromisoformat(field('day'))
        if day<localdate() or field('doctor') not in doctors or not 1<=len(field('pet'))<=60:
            return error('Проверьте дату, врача и кличку.')
        rows=[(p,u.cart[str(p.id)]) for p in catalog().filter(id__in=u.cart)]
        if not rows or len(rows)!=len(u.cart): return error('Выберите доступные услуги.')
        Order.objects.create(user=u,pet=field('pet'),doctor=field('doctor'),day=day,
            services=', '.join(f'{p.name} × {n}' for p,n in rows),total=sum(p.price*n for p,n in rows))
        u.cart={}
        u.save(update_fields=['cart'])
        r.session['cart']={}
        log(r,'Заявка на приём')
    else: return error('Неизвестный запрос.',404)
    return ok()

urlpatterns=[path('admin/',admin.site.urls),path('api/<str:task>',api),path('',page)]
urlpatterns += [path(s+'/',page,{'section':s}) for s in ('services','doctors','booking','account')]
from django.views.generic import RedirectView
urlpatterns.append(path('favicon.ico',RedirectView.as_view(url='/static/pet.svg')))
