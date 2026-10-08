from django.db import models

class tortchi(models.Model):
    nomi = models.CharField(max_length=99)
    narxi = models.DecimalField(max_digits=10, decimal_places=2)
    tort_img = models.ImageField(upload_to='tort_img')
    kishi_soni = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.nomi
# Create your models here.


class Contact(models.Model):
    ism = models.CharField(max_length=100)
    email = models.EmailField()
    telefon = models.CharField(max_length=20)
    xabar = models.TextField()
    sana = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ism
    
    
    

class Buyurtma(models.Model):
    tort = models.ForeignKey(tortchi, on_delete=models.CASCADE)
    ism = models.CharField(max_length=50)
    familiya = models.CharField(max_length=50)
    telefon = models.CharField(max_length=20)
    manzil = models.TextField()

    miqdor = models.PositiveIntegerField(default=1)
    jami_narx = models.DecimalField(max_digits=10, decimal_places=2)
    oldindan_tolov = models.DecimalField(max_digits=10, decimal_places=2)

    holat = models.CharField(
        max_length=30,
        default="50% to'landi"
    )

    sana = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ism} - {self.tort.nomi}"