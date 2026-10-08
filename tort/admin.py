from django.contrib import admin
from .models import tortchi, Contact, Buyurtma

admin.site.register(tortchi)
admin.site.register(Contact)
admin.site.register(Buyurtma)

# @admin.register(Buyurtma)
class BuyurtmaAdmin(admin.ModelAdmin):
    list_display = ('tort', 'ism', 'familiya', 'telefon', 'miqdor', 'jami_narx', 'oldindan_tolov', 'holat', 'sana')
    list_filter = ('holat', 'sana')
    search_fields = ('ism', 'familiya', 'telefon')