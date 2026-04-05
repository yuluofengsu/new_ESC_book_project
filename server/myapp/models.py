from django.db import connection, models


class User(models.Model):
    GENDER_CHOICES = (
        ('M', '男'),
        ('F', '女'),
    )
    ROLE_CHOICES = (
        ('0', '管理员'),
        ('1', '普通用户'),
    )
    STATUS_CHOICES = (
        ('0', '正常'),
        ('1', '封号'),
    )
    id = models.BigAutoField(primary_key=True)
    username = models.CharField(max_length=50, null=True)
    password = models.CharField(max_length=50, null=True)
    role = models.CharField(max_length=2, blank=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')
    nickname = models.CharField(blank=True, null=True, max_length=20)
    avatar = models.FileField(upload_to='avatar/', null=True)
    mobile = models.CharField(max_length=13, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    description = models.TextField(max_length=200, null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)
    score = models.IntegerField(default=0, blank=True, null=True)
    push_email = models.CharField(max_length=40, blank=True, null=True)
    push_switch = models.BooleanField(blank=True, null=True, default=False)
    admin_token = models.CharField(max_length=32, blank=True, null=True)
    token = models.CharField(max_length=32, blank=True, null=True)

    class Meta:
        db_table = "b_user"


class Tag(models.Model):
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_tag"


class Classification(models.Model):
    list_display = ("title", "id")
    id = models.BigAutoField(primary_key=True)
    pid = models.IntegerField(blank=True, null=True, default=-1)
    title = models.CharField(max_length=100, blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return self.title

    class Meta:
        db_table = "b_classification"


class Book(models.Model):
    # 定义图书的状态选择字段
    STATUS_CHOICES = (
        ('0', '上架'),  # '0'表示图书已上架
        ('1', '下架'),  # '1'表示图书已下架
    )

    # 主键字段，自增长的BigAutoField类型
    id = models.BigAutoField(primary_key=True)

    # 图书所属分类的外键字段，关联到Classification模型
    classification = models.ForeignKey(Classification, on_delete=models.CASCADE, blank=True, null=True,
                                       related_name='classification_book')
    # 图书的标签，Many-to-Many关系，表示一书可以有多个标签
    tag = models.ManyToManyField(Tag, blank=True)

    # 图书的标题，最大长度100，可为空
    title = models.CharField(max_length=255, blank=True, null=True)

    # 图书的原始标题，最大长度100，可为空
    original_title = models.CharField(max_length=255, blank=True, null=True)

    # 图书封面图片，存储路径为'cover/'，可以为空
    cover = models.ImageField(upload_to='cover/', null=True)

    # 图书的作者，最大长度50，可为空
    author = models.CharField(max_length=50, blank=True, null=True)

    # 图书的译者，最大长度50，可为空
    translator = models.CharField(max_length=50, blank=True, null=True)

    # 图书简介，最大长度1000，可为空
    description = models.TextField(max_length=1000, blank=True, null=True)

    # 图书的出版社，最大长度50，可为空
    press = models.CharField(max_length=50, blank=True, null=True)

    # 图书的页数，默认为0
    page_count = models.IntegerField(default=0)

    # 图书的价格，最大长度50，可为空
    price = models.CharField(max_length=50, blank=True, null=True)

    # 图书的ISBN编号，最大长度50，可为空
    isbn = models.CharField(max_length=50, blank=True, null=True)

    # 图书的出版日期，字段类型为DateField
    pub_date = models.DateField(null=True)

    # 图书的上架时间，字段类型为DateTimeField
    online_time = models.DateTimeField(null=True)

    # 图书的状态（上架或下架），默认为'0'（上架）
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')

    # 图书的库存量，默认为0
    repertory = models.IntegerField(default=0)

    # 图书的评分，默认为0
    score = models.CharField(max_length=10, default=0)

    # 图书的装帧类型，最大长度10，可为空
    layout = models.CharField(max_length=10, blank=True, null=True)

    # 图书的创建时间，自动记录创建时间
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    # 图书的浏览量，默认为0
    pv = models.IntegerField(default=0)

    # 图书的推荐次数，默认为0
    recommend_count = models.IntegerField(default=0)

    # 图书的愿望清单，Many-to-Many关系，表示哪些用户想看此书
    wish = models.ManyToManyField(User, blank=True, related_name="wish_books")

    # 图书在愿望清单中的数量，默认为0
    wish_count = models.IntegerField(default=0)

    # 图书的收藏数，Many-to-Many关系，表示哪些用户收藏了此书
    collect = models.ManyToManyField(User, blank=True, related_name="collect_books")

    # 图书的收藏次数，默认为0
    collect_count = models.IntegerField(default=0)

    class Meta:
        # 指定数据库表名为 "b_book"
        db_table = "b_book"


class Comment(models.Model):
    id = models.BigAutoField(primary_key=True)
    content = models.CharField(max_length=200, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_comment')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, related_name='book_comment')
    comment_time = models.DateTimeField(auto_now_add=True, null=True)
    like_count = models.IntegerField(default=0)
    liked_users = models.ManyToManyField(User, related_name='liked_comments', blank=True)

    class Meta:
        db_table = "b_comment"


def ensure_comment_like_table():
    through_model = Comment.liked_users.through
    table_name = through_model._meta.db_table

    if table_name in connection.introspection.table_names():
        return

    try:
        with connection.schema_editor() as schema_editor:
            schema_editor.create_model(through_model)
    except Exception:
        if table_name not in connection.introspection.table_names():
            raise


class Record(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_record')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, related_name='book_record')
    title = models.CharField(max_length=100, blank=True, null=True)
    classification = models.ForeignKey(Classification, on_delete=models.CASCADE, null=True,
                                       related_name='classification')
    record_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_record"


class LoginLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    username = models.CharField(max_length=50, blank=True, null=True)
    ip = models.CharField(max_length=100, blank=True, null=True)
    ua = models.CharField(max_length=200, blank=True, null=True)
    log_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_login_log"


class OpLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    re_ip = models.CharField(max_length=100, blank=True, null=True)
    re_time = models.DateTimeField(auto_now_add=True, null=True)
    re_url = models.CharField(max_length=200, blank=True, null=True)
    re_method = models.CharField(max_length=10, blank=True, null=True)
    re_content = models.CharField(max_length=200, blank=True, null=True)
    access_time = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        db_table = "b_op_log"


class ErrorLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    ip = models.CharField(max_length=100, blank=True, null=True)
    url = models.CharField(max_length=200, blank=True, null=True)
    method = models.CharField(max_length=10, blank=True, null=True)
    content = models.CharField(max_length=200, blank=True, null=True)
    log_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_error_log"


class Borrow(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_borrow')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, related_name='book_borrow')
    status = models.CharField(max_length=2, blank=True, null=True)  # 1借出 2已还
    borrow_time = models.DateTimeField(auto_now_add=True, null=True)
    expect_time = models.DateTimeField(null=True)  # 应还时间
    return_time = models.DateTimeField(null=True)
    delayed = models.BooleanField(blank=True, null=True, default=False)  # 是否延期
    delay_request_status = models.CharField(max_length=1, blank=True, null=True, default='0')
    request_delay_days = models.IntegerField(blank=True, null=True, default=0)
    approved_delay_days = models.IntegerField(blank=True, null=True, default=0)
    delay_request_time = models.DateTimeField(null=True)
    delay_process_time = models.DateTimeField(null=True)

    class Meta:
        db_table = "b_borrow"


def ensure_borrow_extension_fields():
    cursor = connection.cursor()
    table_name = Borrow._meta.db_table
    columns = {column.name for column in connection.introspection.get_table_description(cursor, table_name)}
    required_fields = [
        'delay_request_status',
        'request_delay_days',
        'approved_delay_days',
        'delay_request_time',
        'delay_process_time'
    ]

    with connection.schema_editor() as schema_editor:
        for field_name in required_fields:
            if field_name not in columns:
                schema_editor.add_field(Borrow, Borrow._meta.get_field(field_name))
                columns.add(field_name)


class BorrowLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_borrow_log')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, related_name='book_borrow_log')
    action = models.CharField(max_length=2, blank=True, null=True)
    log_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_borrow_log"


class Banner(models.Model):
    id = models.BigAutoField(primary_key=True)
    image = models.ImageField(upload_to='banner/', null=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE, null=True, related_name='book_banner')
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_banner"


class Ad(models.Model):
    id = models.BigAutoField(primary_key=True)
    image = models.ImageField(upload_to='ad/', null=True)
    link = models.CharField(max_length=500, blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_ad"


class Notice(models.Model):
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    content = models.CharField(max_length=1000, blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_notice"


class Address(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_address')
    name = models.CharField(max_length=100, blank=True, null=True)
    mobile = models.CharField(max_length=30, blank=True, null=True)
    desc = models.CharField(max_length=300, blank=True, null=True)
    default = models.BooleanField(blank=True, null=True, default=False)  # 是否默认地址
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_address"


class CommunityPost(models.Model):
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    content = models.TextField(max_length=2000, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_community_post')
    create_time = models.DateTimeField(auto_now_add=True, null=True)
    views = models.IntegerField(default=0)
    like_count = models.IntegerField(default=0)
    liked_users = models.ManyToManyField(User, related_name='liked_posts', blank=True)

    class Meta:
        db_table = "b_community_post"


class ReadingEvent(models.Model):
    STATUS_CHOICES = (
        ('0', '未开始'),
        ('1', '进行中'),
        ('2', '已结束'),
    )
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(max_length=2000, blank=True, null=True)
    cover = models.ImageField(upload_to='event/', null=True)
    start_time = models.DateTimeField(null=True)
    end_time = models.DateTimeField(null=True)
    create_time = models.DateTimeField(auto_now_add=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')

    class Meta:
        db_table = "b_reading_event"


class CommunityComment(models.Model):
    id = models.BigAutoField(primary_key=True)
    content = models.CharField(max_length=500, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_community_comment')
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, null=True, blank=True, related_name='post_comment')
    event = models.ForeignKey(ReadingEvent, on_delete=models.CASCADE, null=True, blank=True, related_name='event_comment')
    create_time = models.DateTimeField(auto_now_add=True, null=True)
    like_count = models.IntegerField(default=0)
    liked_users = models.ManyToManyField(User, related_name='liked_community_comments', blank=True)

    class Meta:
        db_table = "b_community_comment"

def ensure_community_comment_like_table():
    through_model = CommunityComment.liked_users.through
    table_name = through_model._meta.db_table

    if table_name in connection.introspection.table_names():
        return

    try:
        with connection.schema_editor() as schema_editor:
            schema_editor.create_model(through_model)
    except Exception:
        if table_name not in connection.introspection.table_names():
            raise


def sync_community_comment_like_count(comment):
    ensure_community_comment_like_table()
    liked_count = comment.liked_users.count()
    if comment.like_count != liked_count:
        CommunityComment.objects.filter(pk=comment.pk).update(like_count=liked_count)
        comment.like_count = liked_count
    return liked_count


def sync_community_comment_like_counts(comments):
    synced_comments = []
    for comment in comments:
        sync_community_comment_like_count(comment)
        synced_comments.append(comment)
    return synced_comments
