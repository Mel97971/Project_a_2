from django.db import models
from django.contrib.auth.models import User
import json

class Canvas(models.Model):
    title = models.CharField(max_length=100)
    seed_hash = models.CharField(max_length=64, blank=True, null=True) #Monad block hash
    created_at = models.DateField(auto_now_add=True)
    community = models.CharField(max_length=50, default="monad")
    
    def __str__(self):
        return self.title 

class CastStroke(models.Model):
    COLOR_CHOICES =[
        ('#FF4136', 'Speed(Red)'),
        ('#0074D9', 'EVM Equivalance(Blue)'),
        ('#2ECC40', 'Parallel Execution(Green)'),
        ('#FFDC00', 'Decentralization(Yellow)'),
        ('#B10DC9', 'Developer Focus(Purple)'),
    ]
    canvas = models.ForeignKey('Canvas', on_delete=models.CASCADE, related_name='strokes')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    farcaster_id = models.CharField(max_length=66) # Farcaster user ID
    color = models.CharField(max_length=7, choices= COLOR_CHOICES) 
    karma = models.IntegerField(default=1)
    monad_tx_hash = models.CharField(max_length=66, default='pending') #Monad transaction
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.color}"
    
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farcaster_username = models.CharField(max_length=80)
    pigment_balance = models.IntegerField(default=10) #Starting pigments
    special_brushes = models.TextField(default='[]') #Unlocked brushes
 
    def __str__(self):
        return f"{self.farcaster_username}'s profile"
    
    def get_special_brushes(self):
        try:
            return json.loads(self.special_brushes)
        except:
            return []

    def set_special_brushes(self, brushes_list):
        self.special_brushes = json.dumps(brushes_list)    
      
        
        


