"""
Curio Accounts — URL Routing
"""
from django.urls import path
from apps.accounts.views import UserDataWipeView

app_name = 'accounts'

urlpatterns = [
    path('user/data', UserDataWipeView.as_view(), name='user-data-wipe'),
    path('learning/user/data', UserDataWipeView.as_view(), name='learning-user-data-wipe'),
]
