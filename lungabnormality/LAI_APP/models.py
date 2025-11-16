from django.db import models

# Create your models here.


class login_table(models.Model):
    id = models.AutoField(primary_key=True)  # Explicit primary key
    username = models.CharField(max_length=40, unique=True)  # Ensures unique usernames
    password = models.CharField(max_length=40)
    type = models.CharField(max_length=40)

class user_table(models.Model):
    id = models.AutoField(primary_key=True)  # Explicit primary key
    LOGIN = models.ForeignKey(login_table, on_delete=models.CASCADE)
    name = models.CharField(max_length=40)
    job = models.CharField(max_length=40)
    gender = models.CharField(max_length=40)
    phoneno = models.BigIntegerField()
    email = models.CharField(max_length=40)

class Doubt_table(models.Model):
    id = models.AutoField(primary_key=True)  # Explicit primary key
    USERID = models.ForeignKey(user_table, on_delete=models.CASCADE)
    doubt = models.CharField(max_length=40)
    date = models.DateField(max_length=40)
    reply = models.CharField(max_length=100)

class Feedback(models.Model):
    id = models.AutoField(primary_key=True)  # Explicit primary key
    USERID = models.ForeignKey(user_table, on_delete=models.CASCADE)
    feedback = models.CharField(max_length=40)
    date = models.DateField(max_length=40)
    reply = models.CharField(max_length=100)
