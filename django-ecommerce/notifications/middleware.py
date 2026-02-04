# notifications/middleware.py
from urllib.parse import parse_qs
from channels.middleware import BaseMiddleware
from rest_framework_simplejwt.tokens import UntypedToken
from django.contrib.auth import get_user_model
from django.db import close_old_connections
from jwt import DecodeError, InvalidTokenError
from django.conf import settings
import jwt

User = get_user_model()

class JwtAuthMiddleware(BaseMiddleware):
    """
    Token example: ws://.../ws/notifications/?token=<access_token>
    """

    async def __call__(self, scope, receive, send):
        query_string = scope.get("query_string", b"").decode()
        params = parse_qs(query_string)
        token = params.get("token")
        if token:
            token = token[0]
            try:
                # Validate token (using PyJWT decode with SECRET_KEY)
                decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
                user_id = decoded.get("user_id")
                close_old_connections()
                try:
                    user = await database_sync_to_async(User.objects.get)(id=user_id)
                    scope["user"] = user
                except User.DoesNotExist:
                    scope["user"] = None
            except Exception:
                scope["user"] = None
        return await super().__call__(scope, receive, send)
