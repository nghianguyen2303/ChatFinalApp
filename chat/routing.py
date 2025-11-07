from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
<<<<<<< Updated upstream
    re_path(r"ws/chat/(?P<username>\w+)/$", consumers.ChatConsumer.as_asgi()),
    re_path(r"ws/group/(?P<group_id>\d+)/$", consumers.GroupChatConsumer.as_asgi()),
=======
    # chat cá nhân: cho phép chữ, số, _, ., @, +, -
    re_path(r"^ws/chat/(?P<username>[\w.@+-]+)/$", consumers.ChatConsumer.as_asgi()),

    # chat nhóm: group_<id>
    re_path(r"^ws/group/(?P<group_id>\d+)/$", consumers.GroupChatConsumer.as_asgi()),
>>>>>>> Stashed changes
]
