from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import CommunityPost
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import CommunityPostSerializer


@api_view(['GET'])
def list_api(request):
    posts = CommunityPost.objects.select_related('user').all().order_by('-create_time')
    serializer = CommunityPostSerializer(posts, many=True, context={'request': request})
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delete(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    ids = request.GET.get('ids', '')
    if not ids:
        return APIResponse(code=1, msg='参数错误')

    try:
        ids_arr = [item for item in ids.split(',') if item]
        CommunityPost.objects.filter(id__in=ids_arr).delete()
    except Exception:
        return APIResponse(code=1, msg='删除失败')

    return APIResponse(code=0, msg='删除成功')