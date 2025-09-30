
from django.shortcuts import render, redirect, get_list_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from .models import Canvas, CastStroke, UserProfile
from .forms import CanvasForm
import  web3 
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
#import django.core.exceptions import ObjectDoesNotExist
#import random 

def home(request):
    try:
        canvases = Canvas.objects.all()
        return render(request, 'home.html', {'canvases': canvases})
    except Exception as e:
        return HttpResponse(f"<h1>🎨 Karma Canvas</h1><p>Paint with your reputation!</p><p>Error loading template: {e}</p>")


def canvas_detail(request, canvas_id):
    try:
        canvas = get_list_or_404(Canvas, pk=canvas_id)
        strokes = canvas.strokes.all()
        return render(request, 'detail.html', {
                   'canvas': canvas, 
                   'strokes': strokes,
                   'color_choices': CastStroke.COLOR_CHOICES
                   })
    except Exception as e:
        return HttpResponse(f"<h1>Canvas #{canvas_id}</h1><p>Error: {e}</p>")
@login_required
def create_canvas(request):
    # create a new canvas (requires login)
    if request.method == 'POST':
        form = CanvasForm(request.POST)
        if form.is_valid():
            canvas = form.save(commit=False)
            canvas.community = "monad"
            canvas.save()
            return redirect('canvas_detail', canvas_id=canvas.id)
    else:
        form = CanvasForm()
    return render(request, 'create_canvas.html', {'form': form})

@login_required
def add_stroke(request, canvas_id):
    #calculate brush size based on karma
    canvas = get_list_or_404(Canvas, pk=canvas_id)
    #for stroke in stroke:
        #stroke.brush_size = min(30, max(5, stroke.karma // 2))

    if request.method == 'POST':
        color = request.POST.get('color')
        profile, created = UserProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'farcaster_username': request.user.username,
                'pigment_balance': 10
                }
        )
        if profile.pigment_balance <= 0:
            return HttpResponse("<h1>Not enough pigments!</h1><p><a href='/'>Back to Home</a></p>")
        
        CastStroke.objects.create(
            canvas=canvas,
            user=request.user,
            farcaster_id=profile.farcaster_username,
            color=color,
            karma=1
        )
        profile.pigment_balance -= 1
        profile.save()
        return redirect('canvas_detail', canvas_id=canvas_id)
    return redirect('canvas_detail', canvas_id=canvas_id)
        #if form.is_valid():
            #stroke = form.save(commit=False)
            #stroke.canvas = canvas
            #stroke.user = request.user
            #stroke.farcaster_id = request.user.userprofile.farcaster_username
            #Simulate Monad transaction(replace with real integration)
            #stroke.monad_tx_hash = f"0x{random.getrandbits(256):06x}"

            #stroke.save()
            #return redirect('canvas_detail', canvas_id=canvas_id)
        #else:
            #form = StrokeForm()
        #return render(request, 'canvas/detail.html', {
            #'canvas': canvas,
            #'strokes': stroke,
            #'form': form
        #})

#@login_required
#def create_canvas(request):
    #if request.method =='POST':
        #title = request.POST.get('title')
        #new_cavas = Canvas.objects.create(
            #title=title,
            #seed_hash=f"seed{random.getrandbits(64):016x}" #Monad integraion
        #)
        #return redirect('canvas_detail', canvas_id=new_canvas.id)
    #return render(request, 'canvas/create.html')
def singup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(
                user=user,
                farcaster_username=user.username,
                pigment_balance=10,
                special_brushes=[]
            )
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            if user is not None:
                login(request, user)
                return redirect('home')
        #else:
            #pass
    else:
        form=UserCreationForm()
    return render(request, 'registeration/sigup.html', {'form': form})

def add_monad_transaction(stroke):
    w3 = Web3(Web3.HTTPProvider('MONAD_RPC_URL'))
    tx = {
        'to': 'CONTRACT_ADDRESS',
        'value': 0,
        'data': encode_stroke_data(stroke),
        # ... other params
    }
    signed_tx = w3.eth.account.sign_transaction(tx, private_key)
    return w3.eth.send_raw_transaction(signed_tx.rawTransaction)

channel_layer = get_channel_layer()
async_to_sync(channel_layer.group_send)(
    f'canvas_{canvas.id}',
    {
        'type': 'new_stroke',
        'stroke': {
            'x': new_stroke.x,  # Calculate position
            'y': new_stroke.y,
            'size': new_stroke.brush_size,
            'color': new_stroke.color
        }
    }
)
