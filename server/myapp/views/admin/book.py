# Create your views here.
from urllib.parse import quote

from django.http import HttpResponse
from rest_framework.decorators import api_view, authentication_classes

from myapp import utils
from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Classification, Book, Tag
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import BookSerializer, UpdateBookSerializer


def get_filtered_books(request):
    keyword = request.GET.get("keyword", None)
    c = request.GET.get("c", None)
    tag = request.GET.get("tag", None)
    if keyword:
        return Book.objects.filter(title__contains=keyword).order_by('-create_time')
    if c:
        classification = Classification.objects.get(pk=c)
        return classification.classification_book.all()
    if tag:
        tag = Tag.objects.get(id=tag)
        return tag.book_set.all()
    return Book.objects.all().order_by('-create_time')


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        books = get_filtered_books(request)

        serializer = BookSerializer(books, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
@authentication_classes([AdminTokenAuthtication])
def export_excel(request):
    books = get_filtered_books(request)
    rows = []
    for index, book in enumerate(books, start=1):
        rows.append(
            f"<tr><td>{index}</td><td>{book.title or ''}</td><td>{book.original_title or ''}</td>"
            f"<td>{book.author or ''}</td><td>{book.translator or ''}</td><td>{book.press or ''}</td>"
            f"<td>{book.page_count or 0}</td><td>{book.price or ''}</td><td>{book.isbn or ''}</td>"
            f"<td>{book.pub_date or ''}</td><td>{'上架' if book.status == '0' else '下架'}</td>"
            f"<td>{book.repertory or 0}</td><td>{book.layout or ''}</td><td>{book.description or ''}</td></tr>"
        )

    html = (
        "<html><head><meta charset='utf-8'></head><body>"
        "<table border='1'>"
        "<tr><th>序号</th><th>书名</th><th>原书名</th><th>作者</th><th>译者</th><th>出版社</th>"
        "<th>页数</th><th>价格</th><th>ISBN</th><th>出版日期</th><th>状态</th><th>库存</th><th>装帧</th><th>简介</th></tr>"
        + ''.join(rows) +
        "</table></body></html>"
    )
    response = HttpResponse(html, content_type='application/vnd.ms-excel; charset=utf-8')
    file_name = quote('图书管理导出.xls')
    response['Content-Disposition'] = f"attachment; filename*=UTF-8''{file_name}"
    return response


@api_view(['GET'])
def detail(request):

    try:
        pk = request.GET.get('id', -1)
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    if request.method == 'GET':
        serializer = BookSerializer(book)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def create(request):

    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    serializer = BookSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)
        utils.log_error(request, '参数错误')

    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def update(request):

    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = UpdateBookSerializer(book, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    else:
        print(serializer.errors)
        utils.log_error(request, '参数错误')

    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delete(request):

    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        ids = request.GET.get('ids')
        ids_arr = ids.split(',')
        Book.objects.filter(id__in=ids_arr).delete()
    except Book.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')
