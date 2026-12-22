from clinic.models import *
from pathlib import Path
import secrets
from django.db import transaction

@transaction.atomic
def fill():
    if User.objects.filter(is_superuser=True).exists(): return
    password=secrets.token_urlsafe(14)
    User.objects.create_superuser('admin@vet.test','admin@vet.test',password,first_name='Администратор')
    Path('ADMIN.txt').write_text('admin@vet.test\n'+password)
    groups=['Приём','Диагностика','Профилактика']
    for i,(name,price,description) in enumerate([
        ('Приём терапевта',1500,'Осмотр кошки или собаки и план дальнейшего обследования.'),
        ('УЗИ',2100,'Исследование органов брюшной полости с заключением.'),
        ('Вакцинация',1800,'Осмотр перед прививкой и отметка в паспорте питомца.'),
        ('Приём кардиолога',2600,'Консультация по работе сердца и разбор результатов обследований.'),
        ('Анализ крови',1100,'Забор крови и общий клинический анализ.'),
        ('Чипирование',1400,'Установка микрочипа и проверка его номера сканером.'),
        ('Приём дерматолога',1900,'Осмотр кожи, шерсти и ушей питомца.'),
        ('Рентген',1700,'Один снимок в выбранной проекции и его описание.'),
        ('Уход за когтями',450,'Стрижка когтей и осмотр подушечек лап.')]):
        cat,_=Category.objects.get_or_create(name=groups[i%3],alias='group'+str(i%3))
        art='art'+str(i%6)+'.svg'
        p=Product.objects.create(category=cat,name=name,price=price,alias='service'+str(i),description=description,short_description=description,image=art)
        Image.objects.create(product=p,image=art,title=name)
        Property.objects.create(product=p,property_name='Время',property_value=str([30,25,20][i%3])+' мин')
fill()
