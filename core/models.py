from django.db import models

# Create your models here.
class Studnet(models.Model):
    ID=models.AutoField(primary_key=True,verbose_name='number',db_column='std_id')
    name=models.CharField(max_length=50,verbose_name='student name')
    national_id=models.BigIntegerField(unique=True,verbose_name='id_card')
    address=models.TextField()
    email=models.EmailField(unique=True)
    age=models.PositiveSmallIntegerField()
    birth_date=models.DateTimeField(auto_now_add=True)
    major=models.CharField