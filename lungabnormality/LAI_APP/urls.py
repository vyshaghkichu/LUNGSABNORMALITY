
from django.contrib import admin
from django.urls import path, include

from LAI_APP import views

urlpatterns = [
    path('',views.login),
    path('forget_password',views.forget_password),
    path('forget_password_post',views.forget_password_post),
    path('feedback',views.feedback),
    path('feedback_search',views.feedback_search),
    path('viewdoubt',views.viewdoubt),
    path('viewuser',views.viewuser),
    path('viewuser_search',views.viewuser_search),
    path('AdminHome',views.AdminHome),
    path('login_post',views.login_post),
    path('feedbackreply_post',views.feedbackreply_post),
    path('feedbackreply/<id>',views.feedbackreply),
    path('doubtreply_post', views.doubtreply_post),
    path('doubtreply/<id>', views.doubtreply),
    path('logout',views.logout),



    path('and_login', views.and_login),
    path('registrationcode', views.registrationcode),
    path('forgot_password', views.forgot_password),
    path('/view_profile', views.view_profile),
    path('submit_feedback', views.submit_feedback),
    path('submit_doubt', views.submit_doubt),
    path('get_feedbacks', views.get_feedbacks),
    path('view_doubts', views.view_doubts),
    path('delete_doubt', views.delete_doubt),
    path('change_password', views.change_password),
    path('verify_otp', views.verify_otp),
    path('/upload_image', views.upload_image),
    path('/upload_image1', views.upload_image1),
    path('login', views.login),



]

