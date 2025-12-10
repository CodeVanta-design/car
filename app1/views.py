# import razorpay
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.shortcuts import render
from django.core.mail import send_mail 
import random
from app1.models import Data,Blog,Myride,Rideinfo
from . serializers import UserSerializer
from rest_framework.views import APIView
from rest_framework.response import Response


import threading
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.db import transaction
from django.contrib import messages
from django.shortcuts import redirect, render
import razorpay
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Myride, Rideinfo, Data


#create your views here

def index(request):
    try:
        request.session['email']
        user = Data.objects.get(email = request.session['email'])
        return render(request, 'index.html', {'user_object' : user})
    except:
        return render(request, 'page_login.html')
def page_register(request):
    try:
        if request.method == 'GET':
            return render(request,'page_register.html')
        else:
            global user_data
            user_data={
                'name' : request.POST['name'],
                'phonenumber' : request.POST['phonenumber'],
                'email' : request.POST['email'],
                'password' : request.POST['password'],
            }
            if len(request.POST['password']) > 3:
                global c_otp
                c_otp = random.randint(1000,9999)
                subject = 'REGISTATION AT RIDE_HELP'
                massage = f"your otp {c_otp}"
                from_email = settings.EMAIL_HOST_USER
                send_mail(subject, massage, from_email, [request.POST['email']])
                return render(request, 'page_otp.html',{'msg':'check your inbox'})
            else:
                return render(request, 'page_register.html', {'msg':'password length more than four'})
    except:
        return render(request, 'page_register.html', {'msg':'please connect internet'})
        
def page_otp(request):
    if request.method == 'POST':
        if c_otp == int(request.POST['otp']):
            Data.objects.create(
                name = user_data['name'],
                phonenumber = user_data['phonenumber'],
                email = user_data['email'],
                password = user_data['password'],
            )   
            return render(request,'redirect.html')
        else:
            return render(request,'page_otp.html',{'msg':'worng otp'})


def page_login(request):
    if request.method == 'GET':
        return render(request,'page_login.html')
    else:
        try:
            global user
            user_object = user = Data.objects.get(email = request.POST['email'])
            if user_object.password == request.POST['password']:
                request.session['email'] = request.POST['email']
                return render(request, 'page_profile.html',{'user_object':user_object})
            else:
                return render(request,'page_login.html'),
        except:
            return render(request,'page_login.html', {'msg':"your email does't exits'"})

def redirectt(request):
    return render(request, 'redirect.html')

def page_forget(request):
    # if request.method == 'GET':
    #     return render(request, 'page_forget.html')
    # else:
    #     user_email = request.POST['email']
    #     try:
    #         user_object = Data.objects.get(email = user_email)
    #         subject = 'Account Recovery'
    #         message = f"Your password is {user_object.password}."
    #         from_email = settings.EMAIL_HOST_USER
    #         rec = [user_email]
    #         send_mail(subject, message, from_email, rec)
    #         return render(request, 'page_login.html', {'msg':'check mail box'})
    #     except:
    #         return render(request, 'page_forget.html', {'msg':'Account does not exist!!!'})
    if request.method == "GET":
        return render(request,'page_forget.html')
    else:
        u_email = request.POST['email']  
        try:
            user_object = Data.objects.get(email = u_email)
            subject = 'account recovery'
            massage = f"your password is {user_object.password} and email is {user_object.email}"
            from_email = settings.EMAIL_HOST_USER
            rec = [u_email]
            send_mail(subject, massage, from_email, rec)
            return render(request, 'page_login.html',{'msg':'check inbox'})
        except:
            return render(request, 'page_forget.html', {'msg':'email not exist'})

def page_profile(request):
    try:
        user_object = Data.objects.get(email = request.session['email'])
        if request.method == 'POST':
            user_object.name = request.POST['name']
            user_object.phonenumber = request.POST['phonenumber']
            if request.FILES:
                user_object.pic = request.FILES['pic']
            user_object.save()
            return render(request, 'edit_profile.html',{'user_object':user_object})
        else:
            user_object = Data.objects.get(email = request.session['email'])
            return render(request, 'page_profile.html',{'user_object':user_object})
    except:
        return render(request, 'page_profile.html',{'user_object':user_object})

def addblog(request):
    global user_object
    user_object = Data.objects.get(email = request.session['email'])
    # return render(request,'page_addblog.html',{'user_object':user_object})
    if request.method == 'GET':
        user_object = Data.objects.get(email = request.session['email'])
        blogs = Blog.objects.filter(user = user_object)
        # return render(request, 'my_blog.html',{'blogs': blogs, 'user_object':user})
        return render(request, 'page_addblog.html', {'blog':blogs, 'user_object':user_object})
    else:
        user_object = Data.objects.get(email = request.session['email'])
        Blog.objects.create(
            title = request.POST['title'],
            user = user_object,
            content = request.POST['content'],
            pic = request.FILES['pic']
        )
        return render(request, 'page_addblog.html', {'user_object':user_object})

def viewblog(request):
    user_object = Data.objects.get(email = request.session['email'])
    all_blogs = Blog.objects.all()
    return render(request, 'page_blogs.html', {'all_blogs': all_blogs, 'user_object': user_object})

def createride(request):
    if request.method == 'GET':
        user_object = Data.objects.get(email = request.session['email'])
        all_ride = Myride.objects.filter(user = user_object)
        return render(request, 'createride.html',{'allride':all_ride, 'user_object':user_object})
    else:
        user_object = Data.objects.get(email = request.session['email'])
        Myride.objects.create(
            pickup_point = request.POST['pickup'],
            pickout_point = request.POST['drop'],
            user = user_object,
            date = request.POST['date'],
            phone_number = request.POST['phonenumber'],
            price = request.POST['price'],
            allowed_participants = request.POST['maxnumber'],
            arrival_time = request.POST['arrivaltime'],
            drop_time = request.POST['droptime']
        )
        all_ride = Myride.objects.filter(user = user_object)
        return render(request, 'createride.html',{'allride':all_ride, 'user_object':user_object})

def findride(request):
    if request.method == 'POST':
        st = request.POST['find']
        if st!=None:
            all_ride = Myride.objects.filter(pickup_point = st)
            user_object = Data.objects.get(email = request.session['email'])
            return render(request, 'allride.html', {'allrides': all_ride, 'user_object': user_object})
    else:
        user_object = Data.objects.get(email = request.session['email'])
        all_ride = Myride.objects.all()
        return render(request, 'allride.html', {'allrides': all_ride, 'user_object': user_object})

# def bookride(request,pk):
#     if request.method == 'GET':
#         user_object = Data.objects.get(email = request.session['email'])
#         all_ride = Myride.objects.get(id = pk)
#         return render(request, 'bookride.html',{'allride': all_ride,'user_object':user_object, 'ride_id': pk})
#     else:
#         user_object = Data.objects.get(email = request.session['email'])
#         all_ride = Myride.objects.get(id = pk)
#         Rideinfo.objects.create(
#             pickup_point = request.POST['arrivalR'],
#             pickout_point = request.POST['dropR'],
#             arrival_time = request.POST['arrivaltimeR'],
#             drop_time = request.POST['droptimeR'],
#             date = request.POST['dateR'],
#             allowed_participants = request.POST['spaceleftR'],
#             price = request.POST['priceR'],
#             ride_id = request.POST['rideidR'],
#             name = request.POST['nameR'],
#             phone_number = request.POST['phonenumberR'],
    
#             user = user_object,
#             myride = all_ride,
#         )
#         user_objectt = Myride.objects.get(id = pk)
#         a=int(request.POST['spaceleftR'])
#         b=a - 1
#         # int(b)
#         if request.method == 'POST':
#             user_objectt.allowed_participants  = b
#             user_objectt.save()
#         my_ride = Rideinfo.objects.filter(user = user_object)
#         return render(request, 'myride.html',{'myrides':my_ride, 'user_object':user_object})
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from app1.models import Data, Myride, Rideinfo

def send_async_email(subject, to_email, template_name, context):
    """
    Background email sender using threading.
    """
    def _send():
        html_content = render_to_string(template_name, context)  # Render email template
        text_content = f"{subject}"  # Fallback plain text

        email = EmailMultiAlternatives(subject, text_content, settings.EMAIL_HOST_USER, [to_email])
        email.attach_alternative(html_content, "text/html")
        email.send()

    threading.Thread(target=_send).start()
    
def bookride(request, pk):
    try:
        user_object = Data.objects.get(email=request.session['email'])
        ride = Myride.objects.get(id=pk)

        if request.method == 'GET':
            return render(request, 'bookride.html', {
                'allride': ride,
                'user_object': user_object,
                'ride_id': pk
            })

        # POST request (book ride)
        booking = Rideinfo.objects.create(
            pickup_point=request.POST.get('arrivalR'),
            pickout_point=request.POST.get('dropR'),
            arrival_time=request.POST.get('arrivaltimeR'),
            drop_time=request.POST.get('droptimeR'),
            date=request.POST.get('dateR'),
            allowed_participants=request.POST.get('spaceleftR'),
            price=request.POST.get('priceR'),
            ride_id=request.POST.get('rideidR'),
            name=request.POST.get('nameR'),
            phone_number=request.POST.get('phonenumberR'),
            user=user_object,
            myride=ride,
        )

        # Update available participants
        remaining = int(request.POST.get('spaceleftR')) - 1
        ride.allowed_participants = remaining
        ride.save()

        # ---------------- EMAILS (now async + HTML) ----------------

        # Email to ride creator
        send_async_email(
            subject="Your ride has been booked!",
            to_email=ride.user.email,
            template_name="ridecreater_user_email.html",
            context={
                "creator_name": ride.user.name,
                "pickup": ride.pickup_point,
                "drop": ride.pickout_point,
                "date": ride.date,
                "passenger_name": booking.name,
                "passenger_phone": booking.phone_number,
            }
        )

        # Email to user (booking confirmation)
        send_async_email(
            subject=f"Booking Confirmation for Ride #{ride.id}",
            to_email=user_object.email,
            template_name="ride_user_email.html",
            context={
                "user_name": user_object.name,
                "pickup": ride.pickup_point,
                "drop": ride.pickout_point,
                "date": ride.date,
                "arrival": ride.arrival_time,
                "drop_time": ride.drop_time,
                "price": ride.price,
                "driver_name": ride.user.name,
                "driver_phone": ride.phone_number,
            }
        )


        # ----------------------------------------

        messages.success(request, "Ride booked successfully! Confirmation emails sent.")
        my_ride = Rideinfo.objects.filter(user=user_object)
        # return render(request, 'myride.html', {'myrides': my_ride, 'user_object': user_object})
        # messages.success(request, "Ride booked successfully! Confirmation emails sent.")
        return redirect('myride') 
        # return render(request, 'myride.html', {'myrides': my_ride, 'user_object': user_object})


    except Exception as e:
        messages.error(request, f"Error while booking ride: {str(e)}")
        return redirect('createride')


        # return render(request, 'myride.html', {'user_object':user_object, 'allride': all_ride, 'ride_id': pk, 'msg':'book done!!! check ride in [My Ride] option'})












# views.py

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def bookride(request, pk):
    user_object = Data.objects.get(email=request.session['email'])
    ride = Myride.objects.get(id=pk)

    if request.method == 'GET':
        # Create order for Razorpay
        amount = int(ride.price) * 100  # in paisa
        order = client.order.create({
            "amount": amount,
            "currency": "INR",
            "payment_capture": "1"
        })

        return render(request, 'bookride.html', {
            'allride': ride,
            'user_object': user_object,
            'ride_id': pk,
            'razorpay_key': settings.RAZORPAY_KEY_ID,
            'order_id': order['id'],
            'amount': amount,
        })


# views.py
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def payment_success(request, pk):
    try:
        user_object = Data.objects.get(email=request.session['email'])
        ride = Myride.objects.get(id=pk)

        # Payment Verified (Optional: verify signature)
        # ↓ Same logic from your old bookride() after payment success
        booking = Rideinfo.objects.create(
            pickup_point=ride.pickup_point,
            pickout_point=ride.pickout_point,
            arrival_time=ride.arrival_time,
            drop_time=ride.drop_time,
            date=ride.date,
            allowed_participants=ride.allowed_participants,
            price=ride.price,
            ride_id=ride,
            name=user_object.name,
            phone_number=user_object.phonenumber,
            user=user_object,
            myride=ride,
        )

        # Reduce seats
        ride.allowed_participants -= 1
        ride.save()

        # Emails (same as before)
        send_async_email(
            subject="Your ride has been booked!",
            to_email=ride.user.email,
            template_name="ridecreater_user_email.html",
            context={
                "creator_name": ride.user.name,
                "pickup": ride.pickup_point,
                "drop": ride.pickout_point,
                "date": ride.date,
                "passenger_name": booking.name,
                "passenger_phone": booking.phone_number,
            }
        )

        send_async_email(
            subject=f"Booking Confirmation for Ride #{ride.id}",
            to_email=user_object.email,
            template_name="ride_user_email.html",
            context={
                "user_name": user_object.name,
                "pickup": ride.pickup_point,
                "drop": ride.pickout_point,
                "date": ride.date,
                "arrival": ride.arrival_time,
                "drop_time": ride.drop_time,
                "price": ride.price,
                "driver_name": ride.user.name,
                "driver_phone": ride.phone_number,
            }
        )

        messages.success(request, "Payment successful & ride booked! Confirmation email sent.")
        return redirect('myride')

    except Exception as e:
        messages.error(request, f"Payment success but booking failed: {str(e)}")
        return redirect('createride')












from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Myride, Rideinfo

def delete_ride(request, ride_id):
    try:
        # Delete ride info
        rideinfo = get_object_or_404(Rideinfo, id=ride_id)
        rideinfo.delete()

        # Update allowed participants
        myride = get_object_or_404(Myride, id=ride_id)
        myride.allowed_participants += 1
        myride.save()

        messages.success(request, "Ride deleted successfully ✅")
    except Exception as e:
        messages.error(request, f"Error deleting ride: {str(e)}")

    return redirect("myrides")  # apni rides page pe redirect






















def myride(request):
    # Logged-in user ka data lo
    user_object = Data.objects.get(email=request.session['email'])

    # Us user ki saari bookings (Rideinfo)
    my_rides = Rideinfo.objects.filter(user=user_object)

    return render(request, 'myride.html', {
        'myrides': my_rides,
        'user_object': user_object
    })


def information(request, pk):
    user_object = Data.objects.get(email=request.session['email'])

    # Get all bookings related to this Myride (pk)
    all_rides = Rideinfo.objects.filter(myride_id=pk)

    return render(request, 'information.html', {
        'user_object': user_object,
        'allrides': all_rides
    })




from django.db import transaction
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from .models import Rideinfo, Myride, Data

def delete_booking(request, ride_id):
    try:
        with transaction.atomic():
            # Get booking using ride_id
            booking = get_object_or_404(Rideinfo.objects.select_for_update(), id=ride_id)

            # Get related ride directly from booking.myride
            ride = Myride.objects.select_for_update().get(id=booking.myride.id)

            # Delete booking
            booking.delete()

            # Restore seat
            ride.allowed_participants = ride.allowed_participants + 1
            ride.save()

            # Reload updated rides for current user
            user_object = Data.objects.get(email=request.session['email'])
            my_rides = Rideinfo.objects.filter(user=user_object)

            messages.success(request, "Booking deleted successfully! Seat restored.")
            return redirect('myride')

    except Rideinfo.DoesNotExist:
        messages.error(request, "Booking not found. Cannot delete.")
        return redirect('myride')
    except Myride.DoesNotExist:
        messages.error(request, "Ride not found. Cannot update participants.")
        return redirect('myride')
    except Exception as e:
        messages.error(request, f"Error while deleting booking: {str(e)}")
        return redirect('myride')




def reride(request,pk):
    user_objectts = Myride.objects.get(id = pk)
    user_objectts.delete()
        
    user_object = Data.objects.get(email = request.session['email'])
    all_ride = Myride.objects.filter(user = user_object)
    return render(request, 'createride.html',{'allride':all_ride, 'user_object':user_object})

from django.db import transaction
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Rideinfo, Myride

def fire(request, ride_id):
    ride = None  # pre-define so we can use in redirect safely
    try:
        with transaction.atomic():
            # Get the booking (participant)
            booking = Rideinfo.objects.select_for_update().get(id=ride_id)

            # Get related ride
            ride = Myride.objects.select_for_update().get(id=booking.myride_id)

            # Restore seat
            ride.allowed_participants = ride.allowed_participants + 1
            ride.save(update_fields=["allowed_participants"])

            # Delete participant booking
            booking.delete()

            messages.success(
                request, f"Participant '{booking.name}' removed successfully from ride {ride.id}!"
            )

    except Rideinfo.DoesNotExist:
        messages.error(request, "Participant booking not found or already deleted.")
    except Myride.DoesNotExist:
        messages.error(request, "Related ride not found.")
    except Exception as e:
        messages.error(request, f"Unexpected error while removing participant: {str(e)}")

    # ✅ Always redirect safely
    if ride:
        return redirect("information", pk=ride.id)
    else:
        return redirect("myride")  # fallback if ride not found




class UserList(APIView):
    def get(self,request):
        all_data = Data.objects.all()
        ser_object = UserSerializer(all_data, many=True)
        return Response(ser_object.data)

class UserCreate(APIView):
    def post(self, request):
        p_data = request.data
        ser_object = UserSerializer(data = p_data)
        if ser_object.is_valid():
            ser_object.save()
            all_data = Data.objects.all()
            ser_object = UserSerializer(all_data, many=True)
            return Response(ser_object.data)
        else:
            return Response(ser_object.errors)
            
class UserPut(APIView):
    def put(self, request, pk):
        row_obj = Data.objects.get(id = pk)
        ser_object = UserSerializer(row_obj, data= request.data)
        if ser_object.is_valid():
            ser_object.save()
            all_data = Data.objects.all()
            ser_object = UserSerializer(all_data, many=True)
            return Response(ser_object.data)
        else:
            return Response(ser_object.errors)

        
class UserDelete(APIView):
    def delete(self,request, pk):
        row_obj = Data.objects.get(id = pk)
        row_obj.delete()
        all_data = Data.objects.all()
        ser_object = UserSerializer(all_data, many = True)
        return Response(ser_object.data)


# def remove(request,ride_id):
#     # user = Rideinfo.objects.get(id = ride_id)
#     user_add = Myride.objects.get(id = ride_id)
#     a=user_add.allowed_participants
#     b=a + 1
#     int(b)
#     if b >= 0:
#         user_add.allowed_participants  = b
#         user_add.save()

#     user_object = Data.objects.get(email = request.session['email'])
#     my_ride = Rideinfo.objects.filter(ride_id = ride_id)
    # return render(request, 'remove.html',{'myrides':my_ride, 'user_object':user_object})


# def donate(request,pk):
#     #payment
#     #donation table row create
#     myride_object = Myride.objects.get(id = pk)
#     currency = 'INR'
#     amount = 500*100  # Rs. 200
#     amount = amount * 100
#     # Create a Razorpay Order

#     razorpay_order = razorpay_client.order.create(dict(amount=amount, currency=currency, payment_capture='0'))
 
#     # order id of newly created order.
#     razorpay_order_id = razorpay_order['id']
#     callback_url = 'paymenthandler/'
 
#     # we need to pass these details to frontend.
#     global context
#     context = {}
#     context['razorpay_order_id'] = razorpay_order_id
#     context['razorpay_merchant_key'] = settings.RAZOR_KEY_ID
#     context['razorpay_amount'] = amount
#     context['currency'] = currency
#     context['callback_url'] = callback_url
#     context['myride_object'] = myride_object
#     # return render(request, 'bookride.html', context = context)


 
 
# # authorize razorpay client with API Keys.
# razorpay_client = razorpay.Client(
#     auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))


 

 
 
# # we need to csrf_exempt this url as
# # POST request will be made by Razorpay
# # and it won't have the csrf token.
# @csrf_exempt
# def paymenthandler(request):
 
#     # only accept POST request.
#     if request.method == "POST":
#         try:
           
#             # get the required parameters from post request.
#             payment_id = request.POST.get('razorpay_payment_id', '')
#             razorpay_order_id = request.POST.get('razorpay_order_id', '')
#             signature = request.POST.get('razorpay_signature', '')
#             params_dict = {
#                 'razorpay_order_id': razorpay_order_id,
#                 'razorpay_payment_id': payment_id,
#                 'razorpay_signature': signature
#             }
 
#             # verify the payment signature.
#             # result = razorpay_client.utility.verify_payment_signature(
#             #     params_dict)
#             # if result is not None:
#             amount = context['razorpay_amount']  # Rs. 200
#             try:

#                 # capture the payemt
#                 razorpay_client.payment.capture(payment_id, amount)

#                 # render success page on successful caputre of payment
#                 return render(request, 'paymentsucsess.html')
#             except:

#                 # if there is an error while capturing payment.
#                 return render(request, 'paymentfail.html')
            
#         except:
 
#             # if we don't find the required parameters in POST data
#             return HttpResponseBadRequest()
#     else:
#        # if other than POST request is made.
#         return HttpResponseBadRequest()



from django.shortcuts import render, get_object_or_404
from app1.models import Data,Blog,Myride,Rideinfo
# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Myride, ChatMessage

# app1/views.py

from django.shortcuts import render, get_object_or_404, redirect
from .models import Rideinfo, Myride, ChatMessage  # <-- Message model bana lo agar nahi banaya

def ride_chat(request, ride_id):
    # yaha Myride.objects.get() ke jagah Rideinfo use karo
    ride = get_object_or_404(Rideinfo, id=ride_id)

    # saare messages is ride ke nikaalo
    messages = ChatMessage.objects.filter(ride=ride).order_by("timestamp")

    if request.method == "POST":
        text = request.POST.get("text")
        if text:
            ChatMessage.objects.create(
                ride=ride,
                sender=request.user,   # logged-in user hoga
                text=text
            )
        return redirect("ride_chat", ride_id=ride.id)

    return render(request, "ride_chat.html", {
        "ride": ride,
        "messages": messages
    })



def get_messages(request, ride_id):
    ride = get_object_or_404(Myride, id=ride_id)
    messages = ChatMessage.objects.filter(ride=ride).order_by("timestamp")
    data = [{"user": m.user.username, "message": m.message, "time": m.timestamp.strftime("%H:%M")} for m in messages]
    return JsonResponse({"messages": data})

