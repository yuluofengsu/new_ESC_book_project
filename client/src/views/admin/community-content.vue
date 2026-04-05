<template>
  <div class="page-view">
    <div class="table-operation">
      <a-space>
        <a-button @click="handleBatchDelete">批量删除</a-button>
      </a-space>
    </div>
    <div class="table-wrap" ref="tableWrap">
      <a-table
        size="middle"
        rowKey="id"
        :loading="loading"
        :columns="columns"
        :data-source="data"
        :scroll="{ x: 'max-content' }"
        :row-selection="rowSelection()"
        :pagination="{
          size: 'default',
          current: page,
          pageSize: pageSize,
          onChange: (current) => page = current,
          pageSizeOptions: ['10', '20', '30', '40'],
          showSizeChanger: true,
          showTotal: (total) => `共${total}条数据`
        }"
      >
        <span slot="operation" class="operation" slot-scope="text, record">
          <a-space :size="16">
            <a @click="handleDelete(record)">删除</a>
          </a-space>
        </span>
      </a-table>
    </div>
  </div>
</template>

<script>
import {listApi, deleteApi} from '@/api/admin/community'

const columns = [
  {
    title: '序号',
    dataIndex: 'index',
    key: 'index',
    align: 'center',
    width: 70
  },
  {
    title: '用户',
    dataIndex: 'username',
    key: 'username',
    align: 'center',
    width: 140
  },
  {
    title: '标题',
    dataIndex: 'title',
    key: 'title',
    align: 'center',
    width: 220
  },
  {
    title: '内容',
    dataIndex: 'content',
    key: 'content',
    width: 420,
    customRender: (text) => text ? text.substring(0, 80) + (text.length > 80 ? '...' : '') : '--'
  },
  {
    title: '浏览量',
    dataIndex: 'views',
    key: 'views',
    align: 'center',
    width: 100
  },
  {
    title: '点赞数',
    dataIndex: 'like_count',
    key: 'like_count',
    align: 'center',
    width: 100
  },
  {
    title: '发布时间',
    dataIndex: 'create_time',
    key: 'create_time',
    align: 'center',
    width: 180
  },
  {
    title: '操作',
    dataIndex: 'action',
    align: 'center',
    fixed: 'right',
    width: 120,
    scopedSlots: { customRender: 'operation' }
  }
]

export default {
  name: 'CommunityContent',
  data () {
    return {
      loading: false,
      selectedRowKeys: [],
      columns,
      data: [],
      pageSize: 10,
      page: 1
    }
  },
  methods: {
    getList () {
      this.loading = true
      listApi().then(res => {
        this.loading = false
        res.data.forEach((item, index) => {
          item.index = index + 1
        })
        this.data = res.data
      }).catch(err => {
        this.loading = false
        this.$message.error(err.msg || '获取失败')
      })
    },
    rowSelection () {
      return {
        onChange: (selectedRowKeys) => {
          this.selectedRowKeys = selectedRowKeys
        }
      }
    },
    handleDelete (record) {
      const that = this
      this.$confirm({
        title: '确定删除这条社区内容?',
        onOk () {
          deleteApi({
            ids: record.id
          }).then(() => {
            that.$message.success('删除成功')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '删除失败')
          })
        }
      })
    },
    handleBatchDelete () {
      if (this.selectedRowKeys.length <= 0) {
        this.$message.warn('请勾选删除项')
        return
      }
      const that = this
      this.$confirm({
        title: '确定删除选中的社区内容?',
        onOk () {
          deleteApi({
            ids: that.selectedRowKeys.join(',')
          }).then(() => {
            that.$message.success('删除成功')
            that.selectedRowKeys = []
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '删除失败')
          })
        }
      })
    }
  },
  mounted () {
    this.getList()
  }
}
</script>

<style lang="less" scoped>
.table-wrap {
  flex: 1;
}

.page-view {
  min-height: 100%;
  background: #FFF;
  padding: 24px;
  display: flex;
  flex-direction: column;
}

.table-operation {
  height: 50px;
  text-align: right;
}
</style>