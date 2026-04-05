# Create your views here.
from django.db.models import Q
from rest_framework.decorators import api_view

from myapp.handler import APIResponse
from myapp.models import Book, Tag
from myapp.serializers import TagSerializer


def get_tag_related_books(tag):
    direct_books = tag.book_set.all()
    if direct_books.exists():
        return direct_books.distinct(), 'relation'

    keyword = (tag.title or '').strip()
    if not keyword:
        return Book.objects.none(), 'none'

    fallback_books = Book.objects.filter(
        Q(title__icontains=keyword) | Q(description__icontains=keyword)
    ).distinct()
    return fallback_books, 'keyword'


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        tags = Tag.objects.all().order_by('-create_time')
        serializer = TagSerializer(tags, many=True)
        data = []
        for item, tag in zip(serializer.data, tags):
            related_books, source = get_tag_related_books(tag)
            item['book_count'] = related_books.count()
            item['direct_book_count'] = tag.book_set.count()
            item['has_content'] = item['book_count'] > 0
            item['content_source'] = source
            data.append(item)
        return APIResponse(code=0, msg='查询成功', data=data)

