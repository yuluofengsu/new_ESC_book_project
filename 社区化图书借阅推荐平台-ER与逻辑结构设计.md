# 社区化图书借阅和推荐平台 ER 图与逻辑结构设计

## 1. 题目理解

题目描述的业务范围包括三部分：

1. 图书借阅业务：用户可以浏览图书、按分类检索图书、借阅图书、归还图书、评论图书。
2. 图书兴趣业务：用户可以收藏图书、将图书加入心愿单，系统基于收藏行为进行协同过滤推荐。
3. 社区互动业务：用户可以发帖子、浏览帖子、点赞帖子；管理员可以管理图书并发布通知。

因此，该系统本质上是一个融合了图书管理、借阅管理、推荐系统和社区互动的综合平台。

---

## 2. 实体核算

按照概念结构设计的思路，可将系统实体分为核心业务实体、联系实体和辅助实体三类。

### 2.1 核心业务实体

核心业务实体共 9 个：

1. 用户 User
2. 图书 Book
3. 图书分类 Classification
4. 图书标签 Tag
5. 图书评论 Comment
6. 借阅 Borrow
7. 社区帖子 CommunityPost
8. 社区评论 CommunityComment
9. 通知 Notice

### 2.2 联系实体

由于系统中存在多种多对多业务关系，因此建议将下列关系独立建模为联系实体，共 4 个：

1. 图书标签关联 BookTag
2. 图书收藏 Favorite
3. 图书心愿单 Wishlist
4. 帖子点赞 PostLike

说明：

- 从数据库规范化角度看，收藏、心愿单、点赞都不宜只作为简单字段处理。
- 将它们设计成独立实体后，可以记录行为发生时间，便于去重控制、统计分析和推荐算法使用。

### 2.3 辅助扩展实体

为支撑平台完整运行，还可以设计以下扩展实体：

1. 阅读活动 ReadingEvent
2. 收货地址 Address
3. 阅读记录 Record
4. 轮播图 Banner
5. 广告 Ad
6. 登录日志 LoginLog
7. 操作日志 OpLog
8. 异常日志 ErrorLog
9. 借阅日志 BorrowLog

### 2.4 实体总数说明

如果仅从主要业务建模角度统计，本系统核心设计实体为 13 个：

1. User
2. Book
3. Classification
4. Tag
5. BookTag
6. Borrow
7. Comment
8. Favorite
9. Wishlist
10. CommunityPost
11. PostLike
12. CommunityComment
13. Notice

如果将活动、地址、记录和日志类扩展功能一并纳入，则总实体数可扩展到 22 个左右。

---

## 3. 核心实体说明

### 3.1 用户实体 User

用于保存系统中普通用户和管理员的信息。

主要属性：

- id：用户编号，主键
- username：用户名
- password：密码
- role：角色，区分管理员与普通用户
- status：账号状态
- nickname：昵称
- avatar：头像
- mobile：手机号
- email：邮箱
- score：积分
- create_time：创建时间

### 3.2 图书实体 Book

用于保存图书的基础信息、库存信息和统计信息。

主要属性：

- id：图书编号，主键
- classification_id：分类编号，外键
- title：图书名称
- author：作者
- press：出版社
- isbn：ISBN 编号
- repertory：库存
- score：评分
- pv：浏览量
- collect_count：收藏数
- wish_count：心愿单数量
- create_time：创建时间

### 3.3 图书分类实体 Classification

用于表示图书分类，可支持一级分类和二级分类。

主要属性：

- id：分类编号，主键
- pid：父分类编号
- title：分类名称

### 3.4 图书标签实体 Tag

用于描述图书的标签信息，如文学、编程、历史等。

主要属性：

- id：标签编号，主键
- title：标签名称

### 3.5 借阅实体 Borrow

用于保存用户借阅图书的记录。

主要属性：

- id：借阅编号，主键
- user_id：用户编号，外键
- book_id：图书编号，外键
- status：借阅状态
- borrow_time：借阅时间
- expect_time：应还时间
- return_time：归还时间
- delayed：是否延期

### 3.6 图书评论实体 Comment

用于保存用户对图书的评论。

主要属性：

- id：评论编号，主键
- user_id：用户编号，外键
- book_id：图书编号，外键
- content：评论内容
- like_count：评论点赞数
- comment_time：评论时间

### 3.7 收藏实体 Favorite

用于保存用户对图书的收藏关系，是协同过滤推荐的主要数据来源。

主要属性：

- id：收藏编号，主键
- user_id：用户编号，外键
- book_id：图书编号，外键
- create_time：收藏时间

### 3.8 心愿单实体 Wishlist

用于保存用户希望未来借阅或阅读的图书。

主要属性：

- id：心愿单编号，主键
- user_id：用户编号，外键
- book_id：图书编号，外键
- create_time：加入时间

### 3.9 社区帖子实体 CommunityPost

用于保存用户发布的社区帖子。

主要属性：

- id：帖子编号，主键
- user_id：作者编号，外键
- title：帖子标题
- content：帖子内容
- views：浏览量
- like_count：点赞数
- create_time：发布时间

### 3.10 帖子点赞实体 PostLike

用于保存用户对帖子的点赞行为。

主要属性：

- id：点赞编号，主键
- user_id：用户编号，外键
- post_id：帖子编号，外键
- create_time：点赞时间

### 3.11 社区评论实体 CommunityComment

用于保存用户在社区中的评论，可以评论帖子，也可以评论活动。

主要属性：

- id：评论编号，主键
- user_id：用户编号，外键
- post_id：帖子编号，外键，可空
- event_id：活动编号，外键，可空
- content：评论内容
- create_time：评论时间

### 3.12 通知实体 Notice

用于保存管理员发布的系统通知。

主要属性：

- id：通知编号，主键
- admin_id：管理员编号，外键
- title：通知标题
- content：通知内容
- create_time：发布时间

---

## 4. 实体间联系分析

### 4.1 用户与图书

用户与图书之间存在 4 类核心联系：

1. 借阅：用户可以借阅多本图书，一本图书也可以被多个用户借阅，因此通过 Borrow 构成多对多联系。
2. 评论：用户可以评论多本图书，一本图书可以拥有多条评论，因此通过 Comment 构成多对多联系。
3. 收藏：用户可以收藏多本图书，一本图书也可以被多个用户收藏，因此通过 Favorite 构成多对多联系。
4. 心愿单：用户可以将多本图书加入心愿单，一本图书也可以出现在多个用户心愿单中，因此通过 Wishlist 构成多对多联系。

### 4.2 图书与分类

- 一个分类下可以有多本图书。
- 一本图书通常隶属于一个主分类。
- 因此 Classification 与 Book 之间是一对多联系。

### 4.3 图书与标签

- 一本图书可以有多个标签。
- 一个标签也可以用于多本图书。
- 因此 Book 与 Tag 之间是多对多联系，需要通过 BookTag 实现。

### 4.4 用户与社区

1. 发帖：一个用户可以发布多篇帖子，一篇帖子只能由一个用户发布，因此 User 与 CommunityPost 是一对多联系。
2. 点赞：一个用户可以点赞多个帖子，一个帖子可以被多个用户点赞，因此 User 与 CommunityPost 通过 PostLike 构成多对多联系。
3. 社区评论：一个用户可以发表多条评论，帖子和活动也可以分别拥有多条评论，因此 CommunityComment 分别与 User、CommunityPost、ReadingEvent 建立联系。

### 4.5 管理员与通知

- 一个管理员可以发布多条通知。
- 一条通知只能由一个管理员发布。
- 管理员可复用 User 实体，通过 role 字段区分身份。

---

## 5. ER 图

下面给出系统核心业务的 ER 图。为了便于展示，图中重点保留借阅、收藏、心愿单、评论、社区和通知等核心实体，日志类扩展实体未在主图中展开。

```mermaid
erDiagram
    USER {
        bigint id PK
        string username
        string password
        string role
        string status
        string nickname
        string mobile
        string email
        int score
        datetime create_time
    }

    CLASSIFICATION {
        bigint id PK
        bigint pid FK
        string title
    }

    TAG {
        bigint id PK
        string title
    }

    BOOK {
        bigint id PK
        bigint classification_id FK
        string title
        string author
        string press
        string isbn
        int repertory
        decimal score
        int pv
        int collect_count
        int wish_count
    }

    BOOK_TAG {
        bigint id PK
        bigint book_id FK
        bigint tag_id FK
    }

    BORROW {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        string status
        datetime borrow_time
        datetime expect_time
        datetime return_time
        boolean delayed
    }

    COMMENT {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        string content
        int like_count
        datetime comment_time
    }

    FAVORITE {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        datetime create_time
    }

    WISHLIST {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        datetime create_time
    }

    COMMUNITY_POST {
        bigint id PK
        bigint user_id FK
        string title
        text content
        int views
        int like_count
        datetime create_time
    }

    POST_LIKE {
        bigint id PK
        bigint user_id FK
        bigint post_id FK
        datetime create_time
    }

    READING_EVENT {
        bigint id PK
        string title
        datetime start_time
        datetime end_time
        string status
    }

    COMMUNITY_COMMENT {
        bigint id PK
        bigint user_id FK
        bigint post_id FK
        bigint event_id FK
        string content
        datetime create_time
    }

    NOTICE {
        bigint id PK
        bigint admin_id FK
        string title
        text content
        datetime create_time
    }

    CLASSIFICATION ||--o{ CLASSIFICATION : contains
    CLASSIFICATION ||--o{ BOOK : classifies
    BOOK ||--o{ BOOK_TAG : tagged
    TAG ||--o{ BOOK_TAG : belongs

    USER ||--o{ BORROW : borrows
    BOOK ||--o{ BORROW : borrowed_by

    USER ||--o{ COMMENT : writes
    BOOK ||--o{ COMMENT : receives

    USER ||--o{ FAVORITE : favorites
    BOOK ||--o{ FAVORITE : favored_by

    USER ||--o{ WISHLIST : wishes
    BOOK ||--o{ WISHLIST : wished_by

    USER ||--o{ COMMUNITY_POST : publishes
    USER ||--o{ POST_LIKE : clicks
    COMMUNITY_POST ||--o{ POST_LIKE : receives

    USER ||--o{ COMMUNITY_COMMENT : writes
    COMMUNITY_POST ||--o{ COMMUNITY_COMMENT : has
    READING_EVENT ||--o{ COMMUNITY_COMMENT : has

    USER ||--o{ NOTICE : publishes
```

---

## 6. 逻辑结构设计

逻辑结构设计就是将概念实体及其联系转换为关系数据库中的表结构。

### 6.1 主要关系模式

| 关系名 | 关系模式 | 主键 | 外键 | 说明 |
| --- | --- | --- | --- | --- |
| User | User(id, username, password, role, status, nickname, avatar, mobile, email, score, create_time) | id | 无 | 保存普通用户和管理员信息 |
| Classification | Classification(id, pid, title, create_time) | id | pid -> Classification.id | 支持父子分类 |
| Book | Book(id, classification_id, title, author, press, isbn, repertory, score, pv, collect_count, wish_count, create_time) | id | classification_id -> Classification.id | 保存图书基本信息 |
| Tag | Tag(id, title, create_time) | id | 无 | 保存标签信息 |
| BookTag | BookTag(id, book_id, tag_id) | id | book_id -> Book.id；tag_id -> Tag.id | 图书和标签多对多关联 |
| Borrow | Borrow(id, user_id, book_id, status, borrow_time, expect_time, return_time, delayed) | id | user_id -> User.id；book_id -> Book.id | 保存借阅记录 |
| Comment | Comment(id, user_id, book_id, content, like_count, comment_time) | id | user_id -> User.id；book_id -> Book.id | 保存图书评论 |
| Favorite | Favorite(id, user_id, book_id, create_time) | id | user_id -> User.id；book_id -> Book.id | 保存收藏关系 |
| Wishlist | Wishlist(id, user_id, book_id, create_time) | id | user_id -> User.id；book_id -> Book.id | 保存心愿单关系 |
| CommunityPost | CommunityPost(id, user_id, title, content, views, like_count, create_time) | id | user_id -> User.id | 保存社区帖子 |
| PostLike | PostLike(id, user_id, post_id, create_time) | id | user_id -> User.id；post_id -> CommunityPost.id | 保存帖子点赞关系 |
| CommunityComment | CommunityComment(id, user_id, post_id, event_id, content, create_time) | id | user_id -> User.id；post_id -> CommunityPost.id；event_id -> ReadingEvent.id | 保存帖子或活动评论 |
| Notice | Notice(id, admin_id, title, content, create_time) | id | admin_id -> User.id | 保存系统通知 |

### 6.2 主要完整性约束

1. Book.classification_id 必须引用已存在的分类。
2. Borrow.user_id 和 Borrow.book_id 必须分别引用有效用户和图书。
3. Favorite、Wishlist、PostLike 都应设置组合唯一约束，避免重复数据。
4. CommunityComment 中 post_id 与 event_id 至少有一个不为空。
5. Notice.admin_id 应对应 role 为管理员的用户。

### 6.3 推荐模块涉及的逻辑表

协同过滤推荐主要使用 Favorite 表，原因如下：

1. 收藏行为比浏览更稳定，比评论更普遍。
2. 收藏行为是用户明确表达偏好的强信号。
3. Favorite 表天然可以构建用户-图书二值矩阵。

推荐使用的数据关系为：

- User(id, ...)
- Book(id, ...)
- Favorite(user_id, book_id, create_time)

---

## 7. 基于收藏行为的协同过滤设计

### 7.1 设计思想

若两个用户收藏过相似的图书，则认为他们兴趣相近。对于目标用户，可以把与其兴趣相似的其他用户喜欢的图书推荐给他。

### 7.2 数据建模方式

构建用户-图书兴趣矩阵 $R$：

- 若用户 $u$ 收藏了图书 $b$，则 $R(u,b)=1$
- 若用户 $u$ 未收藏图书 $b$，则 $R(u,b)=0$

### 7.3 相似度计算

用户 $u$ 与用户 $v$ 的相似度采用余弦相似度：

$$
sim(u,v)=\frac{\sum_{b \in B}R(u,b)R(v,b)}{\sqrt{\sum_{b \in B}R(u,b)^2}\sqrt{\sum_{b \in B}R(v,b)^2}}
$$

### 7.4 推荐流程

1. 从 Favorite 表抽取所有用户的收藏数据。
2. 构建用户-图书矩阵。
3. 计算目标用户与其他用户的相似度。
4. 选择最相似的若干用户作为邻居用户。
5. 找出这些邻居用户收藏过而目标用户未收藏的图书。
6. 对候选图书进行排序后输出推荐列表。

### 7.5 推荐结果解释

该算法属于基于用户的协同过滤，优点是实现简单、解释性强，适合图书平台前期版本。其核心依赖于收藏数据的质量，因此收藏实体设计必须清晰、稳定，并保证一人对同一本书只保留一条有效收藏记录。

---

## 8. 设计结论

本平台的核心对象可以概括为用户、图书、分类、标签、借阅、评论、收藏、心愿单、帖子、点赞和通知等实体。其中：

1. 借阅、评论、收藏、心愿单构成图书业务主线。
2. 帖子、点赞、社区评论构成社区互动主线。
3. 收藏实体是推荐系统的关键基础数据。
4. 管理员通过图书管理和通知发布支撑平台运营。

因此，在 ER 建模与逻辑结构设计中，最关键的是处理好多对多关系的拆分，尤其是 Favorite、Wishlist、PostLike 和 BookTag。这些联系实体不仅保证数据库结构规范，也直接支撑统计分析和协同过滤推荐的实现。

---

## 9. 与当前项目实现的对应建议

若将该设计与现有项目代码对应，可按以下方式理解：

1. User、Book、Classification、Tag、Borrow、Comment、CommunityPost、CommunityComment、Notice 等主体已经存在。
2. 当前项目中“收藏”“心愿单”“帖子点赞”主要通过多对多字段实现，但在文档中建议独立建表，更符合数据库设计表达。
3. 若后续需要增强推荐准确率，可在 Favorite 的基础上引入 Wishlist 作为辅助兴趣数据，但题目要求中的核心推荐依据仍应写为收藏行为。

以上设计既符合题目要求，也便于后续扩展成详细数据库表设计和 SQL 建表脚本。