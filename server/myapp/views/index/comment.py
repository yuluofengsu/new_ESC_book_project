# Create your views here.
from django.db import transaction
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import AdminTokenAuthtication, TokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Comment, ensure_comment_like_table
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import CommentSerializer


@api_view(['GET'])
@authentication_classes([TokenAuthtication])
def list_api(request):
    if request.method == 'GET':
        bookId = request.GET.get("bookId", None)
        order = request.GET.get("order", 'recent')

        if bookId:
            if order == 'recent':
                orderBy = '-comment_time'
            else:
                orderBy = '-like_count'

            ensure_comment_like_table()
            comments = Comment.objects.select_related("book").filter(book=bookId).order_by(orderBy)
            # print(comments)
            serializer = CommentSerializer(comments, many=True, context={'request': request})
            return APIResponse(code=0, msg='查询成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='bookId不能为空')

@api_view(['GET'])
@authentication_classes([TokenAuthtication])
def list_my_comment(request):
    if request.method == 'GET':
        userId = request.GET.get("userId", None)
        order = request.GET.get("order", 'recent')

        if userId:
            if order == 'recent':
                orderBy = '-comment_time'
            else:
                orderBy = '-like_count'

            ensure_comment_like_table()
            comments = Comment.objects.select_related("book").filter(user=userId).order_by(orderBy)
            # print(comments)
            serializer = CommentSerializer(comments, many=True, context={'request': request})
            return APIResponse(code=0, msg='查询成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='userId不能为空')

@api_view(['POST'])
def create(request):
    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def delete(request):
    try:
        ids = request.GET.get('ids')
        ids_arr = ids.split(',')
        Comment.objects.filter(id__in=ids_arr).delete()
    except Comment.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    return APIResponse(code=0, msg='删除成功')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def like(request):
    ensure_comment_like_table()
    try:
        commentId = request.GET.get('commentId')
        user = request.user
        if not user or not hasattr(user, 'id'):
            return APIResponse(code=1, msg='请先登录')

        with transaction.atomic():
            comment = Comment.objects.select_for_update().get(pk=commentId)
            if comment.liked_users.filter(id=user.id).exists():
                comment.liked_users.remove(user)
                comment.like_count = max(comment.like_count - 1, 0)
                comment.save(update_fields=['like_count'])
                return APIResponse(code=0, msg='取消推荐成功', data={'like_count': comment.like_count, 'has_liked': False})

            comment.liked_users.add(user)
            comment.like_count += 1
            comment.save(update_fields=['like_count'])
            return APIResponse(code=0, msg='推荐成功', data={'like_count': comment.like_count, 'has_liked': True})
    except Comment.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
