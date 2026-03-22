from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .serializers import LoginSerializer, UserSerializer
from rest_framework.authtoken.models import Token
from rest_framework import status

# from django.contrib.auth.models import User
# from .serializers import UserSerializer
# from rest_framework_simplejwt.views import TokenObtainPairView
# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

# Create your views here.

@api_view(['GET'])
def home(request):
    return Response({'message': 'Welcome to the JWT Authentication API'})


# # creating a protected routes
# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def myprotectedroute(request):
#     return Response("you have been granted access to my protected route")



# class MyTokenObtainPairView(TokenObtainPairView):
#     serializer_class = TokenObtainPairSerializer

#     def post(self, request, *args, **kwargs):
#         # Proceed with the parent method to handle token generation
#         try:
#             res = super().post(request, *args, **kwargs)
#         except TokenError as e:
#             raise InvalidToken(e.args[0])
#         # get username from form submission
#         username = request.data.get('username')
#         if username:
#               #    add user data
#             user = User.objects.get(username=username)
#             user_serializer = UserSerializer(user)
#             res.data['user'] = user_serializer.data

#         return res

@api_view(['POST'])        
def login_user(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']

        token, created = Token.objects.get_or_create(user=user)
        user_data = UserSerializer(user).data
        return Response({
            'token': token.key,
            'user': user_data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

