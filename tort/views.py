
from django.shortcuts import render, get_object_or_404, redirect
from .models import tortchi, Contact, Buyurtma
from .telegram_utils import notify_admin, yangi_buyurtma_xabari
 
 
def pie(request):
    tortchilar = tortchi.objects.all()
    return render(request, 'index.html', {
        'tortchilar': tortchilar
    })
 
 
def contact(request):
    if request.method == "POST":
        Contact.objects.create(
            ism=request.POST["ism"],
            email=request.POST["email"],
            telefon=request.POST["telefon"],
            xabar=request.POST["xabar"]
        )
        return redirect("contact")
 
    return render(request, "contact.html")
 
 
def bosh_sahifa(request, id):
    """index.html'dan miqdorni qabul qiladi, yetkazib berish
    formasiga (order.html) o'tkazadi."""
    tort = get_object_or_404(tortchi, id=id)
 
    if request.method == 'POST':
        miqdor = int(request.POST.get('quantity', 1))
        request.session['quantity'] = miqdor
        return redirect('buyurtma', id=id)
 
    return redirect('pie')
 
 
def buyurtma(request, id):
    """order.html - yetkazib berish ma'lumotlarini qabul qilib,
    session'ga saqlaydi va narx xulosasi sahifasiga o'tkazadi."""
    tort = get_object_or_404(tortchi, id=id)
    miqdor = request.session.get('quantity', 1)
    jami = tort.narxi * miqdor
    oldindan = jami / 2
 
    if request.method == 'POST':
        request.session['ism'] = request.POST["ism"]
        request.session['familiya'] = request.POST["familiya"]
        request.session['telefon'] = request.POST["telefon"]
        request.session['manzil'] = request.POST["manzil"]
        return redirect('payment', id=id)
 
    return render(request, 'order.html', {
        "tort": tort,
        "miqdor": miqdor,
        "jami": jami,
        "oldindan": oldindan,
    })
 
 
def payment(request, id):
    """tolov.html - 50% to'lov summasini ko'rsatadi.
    'To'lovni boshlash' bosilganda karta ma'lumotlari sahifasiga (cart) o'tkaziladi."""
    tort = get_object_or_404(tortchi, id=id)
    miqdor = request.session.get('quantity', 1)
    jami = tort.narxi * miqdor
    oldindan = jami / 2
 
    if request.method == 'POST':
        return redirect('cart', id=id)
 
    return render(request, 'tolov.html', {
        "tort": tort,
        "miqdor": miqdor,
        "jami": jami,
        "oldindan": oldindan
    })
 
 
def cart(request, id):
    """Karta ma'lumotlarini (raqam, egasi, muddat, CVV) qabul qiladi.
    Forma yuborilgach, Buyurtma bazaga yoziladi va tasdiq sahifasiga o'tkaziladi."""
    tort = get_object_or_404(tortchi, id=id)
    miqdor = request.session.get('quantity', 1)
    jami = tort.narxi * miqdor
    oldindan = jami / 2
 
    if request.method == 'POST':
        yangi = Buyurtma.objects.create(
            tort=tort,
            ism=request.session.get('ism', ''),
            familiya=request.session.get('familiya', ''),
            telefon=request.session.get('telefon', ''),
            manzil=request.session.get('manzil', ''),
            miqdor=miqdor,
            jami_narx=jami,
            oldindan_tolov=oldindan,
        )
        notify_admin(yangi_buyurtma_xabari(yangi))
        for key in ('quantity', 'ism', 'familiya', 'telefon', 'manzil'):
            request.session.pop(key, None)
        return redirect('tasdiq', id=tort.id)
 
    return render(request, 'cart.html', {
        "tort": tort,
        "miqdor": miqdor,
        "jami": jami,
        "oldindan": oldindan
    })
 
 
def tasdiq(request, id):
    """Buyurtma muvaffaqiyatli qabul qilingani haqidagi yakuniy sahifa."""
    tort = get_object_or_404(tortchi, id=id)
    return render(request, 'tasdiq.html', {"tort": tort})
 
