from django.urls import path
from .views import register, login, logout, me, update_me, delete_me
from .views import roles_api, resources_api, permissions_api, permission_detail

urlpatterns = [
    path('register', register),
    path('login', login),
    path('logout', logout),
    path('me', me),
    path('me/update', update_me),
    path('me/delete', delete_me),

    path('acl/roles', roles_api),
    path('acl/resources', resources_api),
    path('acl/permissions', permissions_api),
    path('acl/permissions/<int:perm_id>', permission_detail),
]