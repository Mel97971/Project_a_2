from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path
from canvas import consumers

application = ProtocolTypeRouter({
    "websocket": URLRouter([
        path('ws/canvas/<int:canvas_id>/', consumers.CanvasConsumer.as_asgi()),
    ]),
})
