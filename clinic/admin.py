from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
admin.site.site_header='Лапа рядом • Управление'
admin.site.register(User,UserAdmin)
admin.site.register(Category)
class Properties(admin.TabularInline):
    model=Property
    extra=0
class Images(admin.TabularInline):
    model=Image
    extra=0
@admin.register(Product)
class Catalog(admin.ModelAdmin):
    list_display=['name','category','price','available']
    list_filter=['category','available']
    search_fields=['name','description']
    prepopulated_fields={'alias':('name',)}
    inlines=[Properties,Images]
@admin.register(Feedback)
class Reviews(admin.ModelAdmin):
    list_display=['user','subject','message','rating','status']
    list_editable=['status']
@admin.register(Order)
class Orders(admin.ModelAdmin):
    list_display=['user','pet','doctor','day','services','total','confirmed']
    list_editable=['confirmed']
@admin.register(Action)
class History(admin.ModelAdmin):
    list_display=['user','action','page','created_at']
