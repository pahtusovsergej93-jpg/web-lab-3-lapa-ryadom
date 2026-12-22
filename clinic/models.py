from django.db import models as m
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class User(AbstractUser):
    email=m.EmailField(unique=True)
    cart=m.JSONField(default=dict,blank=True)
    class Meta:
        db_table='users'
        verbose_name_plural='Пользователи'

class Category(m.Model):
    name=m.CharField('Название',max_length=80)
    alias=m.SlugField(unique=True)
    def __str__(self): return self.name
    class Meta:
        db_table='categories'
        verbose_name_plural='Категории'

class Product(m.Model):
    category=m.ForeignKey(Category,m.PROTECT,verbose_name='Категория')
    manufacturer_id=m.PositiveIntegerField(default=1,verbose_name='Клиника')
    name=m.CharField('Услуга',max_length=100)
    alias=m.SlugField(unique=True)
    short_description=m.CharField('Кратко',max_length=180,blank=True)
    description=m.TextField('Описание')
    price=m.PositiveIntegerField('Цена')
    image=m.CharField('Иллюстрация',max_length=160,default='pet.svg')
    available=m.BooleanField('Доступна',default=True)
    meta_keywords=m.TextField(blank=True)
    meta_description=m.TextField(blank=True)
    meta_title=m.TextField(blank=True)
    def __str__(self): return self.name
    class Meta:
        db_table='products'
        verbose_name_plural='Услуги'
        ordering=['id']

class Property(m.Model):
    product=m.ForeignKey(Product,m.CASCADE)
    property_name=m.CharField(max_length=80)
    property_value=m.CharField(max_length=120)
    property_price=m.PositiveIntegerField(default=0)
    class Meta:
        db_table='product_properties'
        verbose_name_plural='Свойства'

class Image(m.Model):
    product=m.ForeignKey(Product,m.CASCADE,related_name='images')
    image=m.CharField(max_length=160)
    title=m.CharField(max_length=100)
    class Meta:
        db_table='product_images'
        verbose_name_plural='Иллюстрации'

class Record(m.Model):
    user=m.ForeignKey(User,m.CASCADE)
    created_at=m.DateTimeField(auto_now_add=True)
    class Meta:
        abstract=True
        ordering=['-id']

class Feedback(Record):
    subject=m.CharField(max_length=80)
    message=m.TextField()
    rating=m.PositiveSmallIntegerField(validators=[MinValueValidator(1),MaxValueValidator(5)])
    status=m.CharField(max_length=20,default='new',choices=[('new','Новый'),('in_progress','На проверке'),('resolved','Опубликован')])
    class Meta(Record.Meta):
        db_table='feedback'
        verbose_name_plural='Отзывы'

class Action(Record):
    action=m.CharField(max_length=100)
    page=m.CharField(max_length=100)
    class Meta(Record.Meta):
        db_table='user_actions'
        verbose_name_plural='Журнал действий'

class Order(Record):
    pet=m.CharField(max_length=60)
    doctor=m.CharField(max_length=80)
    day=m.DateField()
    services=m.TextField()
    total=m.PositiveIntegerField()
    confirmed=m.BooleanField(default=False)
    class Meta(Record.Meta):
        db_table='orders'
        verbose_name_plural='Заявки'

