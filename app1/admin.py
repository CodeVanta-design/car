from django.contrib import admin
from app1.models import Data, Blog, Myride, Rideinfo

admin.site.register(Myride)
admin.site.register(Rideinfo)

@admin.register(Data)
class UserAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'password']

@admin.register(Blog)
class UserAdminb(admin.ModelAdmin):
    list_display = ['title', 'content']   # fixed: 'tital' → 'title'
