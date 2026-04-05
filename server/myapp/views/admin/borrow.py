# Create your views here.
import datetime

from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Borrow, Book, ensure_borrow_extension_fields
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import BorrowSerializer


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        ensure_borrow_extension_fields()
        borrows = Borrow.objects.all().order_by('-borrow_time')
        serializer = BorrowSerializer(borrows, many=True, context={'request': request})
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def create(request):
    """
    创建借书
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    ensure_borrow_extension_fields()
    data = request.data.copy()
    book = Book.objects.get(pk=data['book'])
    if book.repertory <= 0:
        return APIResponse(code=1, msg='库存不足')

    borrows = Borrow.objects.filter(book=data['book']).filter(user=data['user']).filter(status='1')
    if len(borrows) > 0:
        return APIResponse(code=1, msg='您已经借过该书了')

    create_time = datetime.datetime.now()
    data['create_time'] = create_time
    data['expect_time'] = create_time + datetime.timedelta(days=60)
    data['delay_request_status'] = '0'
    data['request_delay_days'] = 0
    data['approved_delay_days'] = 0
    serializer = BorrowSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        # 减库存
        book.repertory = book.repertory - 1
        book.save()

        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def update(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    ensure_borrow_extension_fields()
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = BorrowSerializer(borrow, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def return_book(request):
    """
    还书
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    ensure_borrow_extension_fields()
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    data = {
        'status': 2
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        # 加库存
        book = Book.objects.get(pk=request.data['book'])
        book.repertory = book.repertory + 1
        book.save()

        return APIResponse(code=0, msg='借书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delay(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    ensure_borrow_extension_fields()
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    action = request.data.get('action', 'approve')
    if borrow.delay_request_status != '1':
        return APIResponse(code=1, msg='当前没有待处理的延期申请')

    if action == 'reject':
        data = {
            'delay_request_status': '3',
            'approved_delay_days': 0,
            'delay_process_time': datetime.datetime.now()
        }
        serializer = BorrowSerializer(borrow, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return APIResponse(code=0, msg='已驳回延期申请', data=serializer.data)
        print(serializer.errors)
        return APIResponse(code=1, msg='处理失败')

    try:
        approved_days = int(request.data.get('approved_delay_days', 0))
    except (TypeError, ValueError):
        approved_days = 0

    if approved_days <= 0:
        return APIResponse(code=1, msg='请输入有效的延期天数')

    data = {
        "delayed": True,
        "expect_time": borrow.expect_time + datetime.timedelta(days=approved_days),
        "delay_request_status": '2',
        "approved_delay_days": approved_days,
        "delay_process_time": datetime.datetime.now()
    }
    serializer = BorrowSerializer(borrow, data=data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='延期处理成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='延期失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delete(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        ids = request.GET.get('ids')
        ids_arr = ids.split(',')
        Borrow.objects.filter(id__in=ids_arr).delete()
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    return APIResponse(code=0, msg='删除成功')
