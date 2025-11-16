import smtplib
import string
from email.mime.text import MIMEText
from random import random
from sqlite3 import IntegrityError
import os
from django.views.decorators.cache import never_cache
import subprocess
from django.contrib import auth
from django.contrib.auth import authenticate, update_session_auth_hash
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import User
from django.core.checks.security import csrf
from django.core.files.storage import FileSystemStorage
from django.core.mail import send_mail
from django.db.models import Q
from django.http.response import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
import datetime  # Add this import

from django.views.decorators.csrf import csrf_exempt
from joblib import logger
from matplotlib import path

from lungabnormality import settings
from .models import *
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout


@never_cache
def login(request):
    auth.logout(request)
    return render(request,"index.html")

def logout(request):
    auth.logout(request)
    return render(request, "index.html")



def login_post(request):
    un=request.POST['textfield']
    pwd=request.POST['textfield2']
    a = login_table.objects.filter(username=un, password=pwd, type='admin')
    if a.exists():
        ob = login_table.objects.get(username=un, password=pwd, type='admin')
        if (ob.username == un and ob.password==pwd):
             request.session['lid'] = ob.id
             if ob.type == "admin":
                obl = auth.authenticate(username="vyshagh2003@gmail.com", password="admin")
                if ob is not None:
                    auth.login(request, obl)
                return HttpResponse('''<script>alert("Welcome");window.location='/AdminHome'</script>''')
             else:
                return HttpResponse('''<script>alert("Invalid username or password");window.location='/'</script>''')
        else:
            return HttpResponse('''<script>alert("Invalid username or password");window.location='/'</script>''')
    else:
        return  HttpResponse('''<script>alert("Invalid username or password");window.location='/'</script>''')

    return render(request,"login.html")


@never_cache
@login_required(login_url='/')
def AdminHome(request):
    return render(request,"adminindex.html")

@never_cache
@login_required(login_url='/')
def feedback(request):
    ob = Feedback.objects.all()
    return render(request,"feedback.html",{'data':ob})

@never_cache
@login_required(login_url='/')
def feedbackreply(request,id):
    request.session['fid']=id
    return render(request,"replyfeeback.html")


@login_required(login_url='/')
def feedbackreply_post(request):
    id=request.session['fid']
    ob = Feedback.objects.get(id=id)
    ob.reply=request.POST['textfield']
    ob.save()
    return redirect("/feedback")

@never_cache
@login_required(login_url='/')
def viewdoubt(request):
    ob = Doubt_table.objects.all()
    return render(request,"viewdoubt.html",{'data':ob})

@never_cache
@login_required(login_url='/')
def doubtreply(request,id):
    request.session['did']=id
    return render(request,"doubtreply.html")

@login_required(login_url='/')
def doubtreply_post(request):
    id=request.session['did']
    ob = Doubt_table.objects.get(id=id)
    ob.reply=request.POST['textfield']
    ob.save()
    return redirect("/viewdoubt")

@never_cache
@login_required(login_url='/')
def viewuser(request):
    ob =user_table.objects.filter(LOGIN__type='user')
    return render(request,"viewuser.html",{'data':ob})


@never_cache
@login_required(login_url='/')
def viewuser_search(request):
    name=request.POST["n1"]
    ob = user_table.objects.filter(name__icontains=name,LOGIN__type='user')
    return render(request,"viewuser.html",{'data':ob})



@login_required(login_url='/')
def feedback_search(request):
    date=request.POST["n2"]
    ob = Feedback.objects.filter(date__icontains=date)
    return render(request,"feedback.html",{'data':ob})


# def and_login(request):
#     if request.method == 'POST':
#         un = request.POST.get('email')
#         pwd = request.POST.get('password')
#
#         try:
#             # Try to find a user with the username and password
#             ob = login_table.objects.get(username=un, password=pwd, type='user')
#             return JsonResponse({"task": "valid", "lid": ob.id,"type":ob.type})
#
#         except login_table.DoesNotExist:
#             # If no user found with username, check for email
#             try:
#                 kk = user_table.objects.get(LOGIN__password=pwd, email=un)
#                 return JsonResponse({"task": "valid", "lid": kk.LOGIN.id,"type":kk.LOGIN.type})
#
#             except user_table.DoesNotExist:
#                 # No user found with either username or email
#                 return JsonResponse({"task": "invalid"})
#
#     else:
#         # Method not allowed
#         return JsonResponse({"task": "invalid request method"}, status=405)






def and_login(request):
    un = request.POST['email']
    pwd = request.POST['password']

    ob1 = login_table.objects.filter(username=un, password=pwd)
    if ob1.exists():
        ob = login_table.objects.get(username=un, password=pwd)
        if ob.username==un and ob.password==pwd:
            if ob.type == 'user':
                return JsonResponse({"task": "valid", "lid": ob.id,"type":ob.type})
            else:
                return JsonResponse({"task": "not",})
        else:
            return JsonResponse({"task": "not", })

    else:
        return JsonResponse({"task": "not",})

def forget_password(request):
    return render(request, 'forgotpass.html')






# def forget_password_post(request):
#     print(request.POST)
#     print("1")
#     email = request.POST['email']
#     print(email)
#     s=login_table.objects.get(username=email)
#
#     print(s, "=============username")
#
#
#     gmail = smtplib.SMTP('smtp.gmail.com', 587)
#     gmail.ehlo()
#     gmail.starttls()
#     gmail.login('vyshagkichuc@gmail.com', 'pvpt mtez atrv ojfv')
#     print("login=======")
#
#     msg = MIMEText("Your new password id : " + str(s.password))
#     print(msg)
#     msg['Subject'] = 'lung Abnormality'
#     msg['To'] = email
#     msg['From'] = 'vyshagkichuc@gmail.com'
#
#     print("ok====")
#
#
#
#     return HttpResponse('''<script>alert('Please Check Mail');window.location='/forget_password'</script>''')


import random
import string
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse
from .models import login_table  # Assuming this is the correct import for your model

def forget_password_post(request):
    em = request.POST['email']
    log = login_table.objects.filter(username=em)

    if log.exists():
        logg = login_table.objects.get(username=em)

        # Generate a random password
        length = 10
        chars = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(random.choice(chars) for _ in range(length))

        # Email content
        subject = 'Temporary Password'
        message = f'Your temporary password is: {password}'


        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [em],
            fail_silently=False  # This will throw an error if email fails
        )

        logg.password = password
        logg.save()

        return HttpResponse(
            '<script>alert("Please check your email for the  password.");window.location="/"</script>')


    else:
        return HttpResponse('<script>alert("Invalid email address.");window.location="/forget_password"</script>')


# def and_login(request):
#     if request.method == 'POST':
#         un = request.POST.get('email').strip()  # Strip any leading/trailing spaces
#         pwd = request.POST.get('password').strip()
#
#         try:
#             # Case-insensitive check for username and password
#             ob = login_table.objects.get(
#                 Q(username__iexact=un) & Q(password=pwd) & Q(type='user')
#             )
#             return JsonResponse({"task": "valid", "lid": ob.id, "type": ob.type})
#
#         except login_table.DoesNotExist:
#             try:
#                 # Case-insensitive check for email and password
#                 kk = user_table.objects.get(
#                     Q(LOGIN__password=pwd) & Q(email__iexact=un)
#                 )
#                 return JsonResponse({"task": "valid", "lid": kk.LOGIN.id, "type": kk.LOGIN.type})
#
#             except user_table.DoesNotExist:
#                 return JsonResponse({"task": "invalid"})
#
#     else:
#         return JsonResponse({"task": "invalid request method"}, status=405)

def registrationcode(request):
    try:
        print(request.POST, "uuuki")
        fname = request.POST['fname']
        job = request.POST['job']
        gender = request.POST['gender']
        email = request.POST['email']
        phone = request.POST['phone']
        uname = request.POST['uname']
        password = request.POST['password']
        o=login_table.objects.filter(username=uname)
        if len(o) ==0:

            lob1 = login_table(username=uname, password=password, type='pending')
            lob1.save()
            lid=lob1.id

            # Create user_table entry
            lob = user_table(
                name=fname,
                job=job,
                gender=gender,
                phoneno=phone,
                email=email,
                LOGIN=lob1
            )
            lob.save()
            otp=random.randint(100000,999999)
            if True:
                try:
                    gmail = smtplib.SMTP('smtp.gmail.com', 587)
                    gmail.ehlo()
                    gmail.starttls()
                    gmail.login('vyshagkichuc@gmail.com', 'pvpt mtez atrv ojfv')
                    print("login=======")
                except Exception as e:
                    print("Couldn't setup email!!" + str(e))
                msg = MIMEText("Your verification otp : " + str(otp))
                print(msg)
                msg['Subject'] = 'lung Abnormality'
                msg['To'] = email
                msg['From'] = 'vyshagkichuc@gmail.com'

                print("ok====")

                try:
                    gmail.send_message(msg)
                except Exception as e:
                    pass
            print("uuuuuuuuu", lob)
            return JsonResponse({'task': 'valid',"lid":lid,"otp":str(otp)})
        else:
            return JsonResponse({'task': 'not'})

    except IntegrityError:
        # Handle unexpected database constraint violations
        return JsonResponse({'task': 'invalid', 'error': 'Database error occurred'})

    except Exception as e:
        # Handle general exceptions
        return JsonResponse({'task': 'invalid', 'error': str(e)})

# def view_profile(request):
#      lid = request.POST['lid']
#      obu=user_table.objects.get(LOGIN__id=lid)
#      return JsonResponse({"task": "valid", "name": obu.name})

def forgot_password(request):
    print(request.POST)
    try:
        print("1")
        print(request.POST)
        email = request.POST['username']
        print(email)
        s=user_table.objects.get(email=email)
        # qry = "SELECT `login`.`password` FROM `student`  JOIN `login` ON `login`.`L_id` = `student`.`L_id` WHERE email=%s"
        # s = selectone(qry, email)
        print(s, "=============")
        if s is None:
            return HttpResponse('''<script>alert('invalid email');window.location='/frget'</script>''')

            # return jsonify({'task': 'invalid email'})
        else:
            try:
                gmail = smtplib.SMTP('smtp.gmail.com', 587)
                gmail.ehlo()
                gmail.starttls()
                gmail.login('vyshagkichuc@gmail.com', 'pvpt mtez atrv ojfv')
                print("login=======")
            except Exception as e:
                print("Couldn't setup email!!" + str(e))
            msg = MIMEText("Your new password id : " + str(s.LOGIN.password))
            print(msg)
            msg['Subject'] = 'lung Abnormality'
            msg['To'] = email
            msg['From'] = 'vyshagkichuc@gmail.com'

            print("ok====")

            try:
                gmail.send_message(msg)
            except Exception as e:
                return JsonResponse({"task":"na"})
            return JsonResponse({"task": "ok"})
    except Exception as e:
        print(e)
        return JsonResponse({"task": "na"})

def view_profile(request):
    lid=request.POST['lid']
    user=user_table.objects.get(LOGIN=lid)
    profile=[{
        'Name':user.name,
        'Job':user.job,
        'Gender':user.gender,
        'Phone':user.phoneno,
        'Email':user.email,

    }]
    return JsonResponse({'status': 'ok',"data":profile})

def submit_feedback(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')  # Assuming user_id is passed from Flutter
        feedback_text = request.POST.get('feedback')

        if user_id and feedback_text:
            try:
                user = user_table.objects.get(id=user_id)  # Fetch the user by ID
                feedback = Feedback(
                    USERID=user,
                    feedback=feedback_text,
                    date=datetime.date.today(),
                    reply="pending"  # Set the reply field to 'pending' initially
                )
                feedback.save()  # Save the feedback

                # Return a response with a reply link for the admin
                return JsonResponse({
                    'status': 'success',
                    'message': 'Feedback submitted successfully.',
                    'reply_link': f'http://your-domain.com/admin/reply/{feedback.id}'  # Provide a URL for replying
                })
            except user_table.DoesNotExist:
                return JsonResponse({
                    'status': 'error',
                    'message': 'User not found.'
                })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid input.'
            })
    else:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid request method.'
        })

def submit_doubt(request):
    from datetime import datetime
    user_i = request.POST['user_id']
    user_id = user_table.objects.get(LOGIN=user_i)  # User ID passed from the Flutter app
    doubt_text = request.POST.get('doubt')  # The doubt text submitted by the user

    Doubt_table.objects.create(
        USERID=user_id,
        doubt=doubt_text,
        date=datetime.now(),
        reply='pending'
    )
    return JsonResponse({'status':'success'})

def verify_otp(request):
    from datetime import datetime
    lid = request.POST['lid']
    ob=login_table.objects.get(id=lid)
    ob.type="user"
    ob.save()
    return JsonResponse({'status':'success'})


def get_feedbacks(request):
    if request.method == 'GET':
        # Retrieve all feedbacks from the database
        feedbacks = Feedback.objects.all().values('id', 'USERID__name', 'feedback', 'date', 'reply')
        feedback_list = list(feedbacks)

        # Construct the JSON response
        response = {
            'status': 'success',
            'feedbacks': feedback_list
        }
        return JsonResponse(response, safe=False)
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)


def view_doubts(request):
    try:
        # Retrieve all doubts from the database
        doubts = Doubt_table.objects.all().values('id', 'USERID__name', 'doubt', 'date', 'reply')
        doubt_list = list(doubts)

        response = {
            'status': 'success',
            'doubts': doubt_list
        }
        return JsonResponse(response, safe=False)

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Error occurred: {str(e)}'}, status=500)


def delete_doubt(request):
    if request.method == 'POST':
        doubt_id = request.POST.get('doubt_id')  # Get the doubt ID from the request

        if doubt_id:
            try:
                # Try to fetch the doubt with the given ID
                doubt = Doubt_table.objects.get(id=doubt_id)
                doubt.delete()  # Delete the doubt from the database

                # Return a success response
                return JsonResponse({'status': 'success', 'message': 'Doubt deleted successfully.'})
            except Doubt_table.DoesNotExist:
                # If the doubt with the given ID does not exist
                return JsonResponse({'status': 'error', 'message': 'Doubt not found.'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid request data.'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})





def change_password(request):
    if request.method == 'POST':
        try:
            lid = request.POST.get('lid')  # Assuming user_id is passed from Flutter
            old_password = request.POST.get('old_password')
            new_password = request.POST.get('new_password')
            confirm = request.POST.get('new_password')

            ob=login_table.objects.get(id=lid)
            if old_password == ob.password:
                if ob.password==new_password:
                    return JsonResponse({'status': 'error', 'message': 'old and new passwords cannot be same.'})
                if new_password==confirm:
                    ob.password=new_password
                    ob.save()
                    return JsonResponse({'status': 'success', 'message': 'Password changed successfully'})
                else:
                    return JsonResponse({'status': 'iggfy', 'message': 'Password changed successfully'})
            return JsonResponse({'status': 'error', 'message': 'Invalid Password.'})






        except Exception as e:
            # Handle any unexpected exceptions
            print(e)
            return JsonResponse({'status': 'error', 'message': f'Error occurred: {str(e)}'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method. Use POST.'})






BASE_DIR = r"C:\Users\user\PycharmProjects\lungabnormality"
MEDIA_DIR = os.path.join(BASE_DIR, "media")
RESULT_FILE = os.path.join(BASE_DIR, "sample.txt")

# Treatment Tips Dictionary
TREATMENT_TIPS = {
    "Cancer": "Consult an oncologist. Treatment may include chemotherapy, radiation, or surgery.",
    "Covid-19": "Isolate, rest, hydrate, and seek medical attention if breathing difficulty occurs.",
    "Emphysema": "Avoid smoking, use inhalers, and consider pulmonary rehabilitation.",
    "Fibrosis": "Consult a pulmonologist, use prescribed medication, and consider oxygen therapy.",
    "Normal": "Your lungs are healthy. Maintain a balanced diet and regular exercise.",
    "Pneumonia": "Rest, antibiotics (if bacterial), and adequate hydration are recommended.",
    "Tuberculosis": "Take a full course of antibiotics (6-9 months). Isolate if contagious.",
}

from .prediction import prediction_function
def upload_image(request):
    """Handles image upload, runs predictions, and returns results with treatment tips."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method. Use POST.'})

    try:
        print(request.FILES)
        print(request.POST)

        # Save the uploaded image
        img = request.FILES['image']
        fs = FileSystemStorage(location=MEDIA_DIR)
        fn = fs.save(img.name, img)
        img_path = os.path.join(MEDIA_DIR, fn)

        # Run external YOLO script
        subprocess.run(
            [r'C:\Users\user\AppData\Local\Programs\Python\Python313\python.exe',
             r'C:\Users\user\Downloads\Yolo\Yolo\fall_detection_main.py'],
            input=img_path.encode('utf-8'),
            check=True
        )

        # Read result from sample.txt
        with open(RESULT_FILE, "r") as file:
            ss = file.readlines()

        # If the image is invalid
        if str(ss[0]).strip().lower() == "false":
            return JsonResponse({'status': 'error', 'message': "Invalid Image"})

        # Run lung abnormality prediction
        result = prediction_function(img_path)
        treatment_tip = TREATMENT_TIPS.get(result, "No treatment tips available.")

        return JsonResponse({'status': 'ok', 'message': result, 'treatment_tips': treatment_tip})

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Error occurred: {str(e)}'})








#
# def upload_image1(request):
#     if request.method == 'POST':
#         print(request.FILES)
#         print(request.POST)
#         img=request.FILES['image1']
#         fs=FileSystemStorage()
#         fn=fs.save(img.name,img)
#
#
#
#         res1=prediction_function(r"C:\Users\user\PycharmProjects\lungabnormality\media/"+fn)
#         print(res1)
#         return JsonResponse({'status': 'ok', 'message1': res1})
#
#     else:
#         return JsonResponse({'status': 'error', 'message1': 'Invalid request method. Use POST.'})
#




from .prediction1 import prediction_function1


def upload_image1(request):
    print(request.FILES, "JJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJ")

    if request.method == 'POST':
        print(request.FILES)
        print(request.POST)

        img = request.FILES['image']
        fs = FileSystemStorage(location=MEDIA_DIR)
        fn = fs.save(img.name, img)
        path = os.path.join(MEDIA_DIR, fn)

        # Run the fall detection script
        result = subprocess.run(
            [r'C:\Users\user\AppData\Local\Programs\Python\Python36\python',
             r'D:\project main\Yolo\Yolo\fall_detection_main.py'],
            input=path.encode('utf-8')
        )

        with open(RESULT_FILE, "r") as file1:
            ss = file1.readlines()

        print(ss, "false", str(ss[0]).strip() == "false")

        try:
            if str(ss[0]).strip() == "false":
                print("True")
                request.session["predicting"] = fn
                return JsonResponse(
                    {'status': 'ok', 'message1': "Invalid Image", 'treatment_tips': "No treatment tips available."})
        except:
            pass

        # Predict lung abnormality
        res1 = prediction_function1(path)
        print(res1)

        # Get treatment tips based on the prediction result
        treatment_tips = TREATMENT_TIPS.get(res1, "No treatment information available.")

        return JsonResponse({'status': 'ok', 'message1': res1, 'treatment_tips': treatment_tips})

    else:
        return JsonResponse({'status': 'error', 'message1': 'Invalid request method. Use POST.'})

def logout_view(request):
    logout(request)
    return redirect('/')
