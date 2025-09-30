import json
from channels.generic.websocket import AsyncWebsocketConsumer

class CanvasConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.canvas_id = self.scope['url_route']['kwargs']['canvas_id']
        self.room_group_name = f'canvas_{self.canvas_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        # Broadcast new stroke to group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'new_stroke',
                'stroke': data
            }
        )

    async def new_stroke(self, event):
        # Send new stroke to client
        await self.send(text_data=json.dumps(event['stroke']))
