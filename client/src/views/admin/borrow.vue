<template>
  <div class="page-view">
    <a-modal
      title="处理延期申请"
      :visible="delayModalVisible"
      @ok="submitDelayApproval"
      @cancel="closeDelayModal"
      ok-text="批准"
      cancel-text="取消"
    >
      <div class="delay-form-row">
        <div class="delay-tip">用户申请延期 {{ delayRecord ? delayRecord.request_delay_days : 0 }} 天</div>
        <a-input-number v-model="approvedDelayDays" :min="1" :max="365" style="width: 100%;" />
      </div>
    </a-modal>
    <div class="table-operation">
      <a-space>
<!--        <a-button type="primary" @click="handleAdd">模拟借书</a-button>-->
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
        <span slot="status" slot-scope="text">
          <a-tag :color="text === '1'? '#2db7f5':'#87d068'">
            {{text === '1'? '借出':'已还'}}
          </a-tag>
        </span>
        <span slot="delayRequestStatus" slot-scope="text, record">
          <a-tag :color="getDelayStatusColor(record)">
            {{ getDelayStatusText(record) }}
          </a-tag>
        </span>
        <span slot="operation" class="operation" slot-scope="text, record">
          <a-space :size="16">
            <a :disabled="record.status === '2'" @click="handleReturn(record)">还书</a>
            <a v-if="record.delay_request_status === '1' && record.status === '1'" @click="handleDelay(record)">处理延期</a>
            <a v-if="record.delay_request_status === '1' && record.status === '1'" @click="handleRejectDelay(record)">驳回</a>
          </a-space>
        </span>
      </a-table>
    </div>
  </div>
</template>

<script>
import {listApi, returnBookApi, delayApi} from '@/api/admin/borrow'

const columns = [
  {
    title: '序号',
    dataIndex: 'index',
    key: 'index',
    align: 'center'
  },
  {
    title: '用户',
    dataIndex: 'username',
    key: 'username',
    align: 'center'
  },
  {
    title: '图书',
    dataIndex: 'title',
    key: 'title',
    align: 'center'
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    align: 'center',
    filters: [
      {text: '借出', value: '1'},
      {text: '已还', value: '2'}
    ],
    onFilter: (value, record) => record.status.includes(value),
    // customRender: (text) => text === '1' ? '借出' : '已还'
    scopedSlots: {customRender: 'status'}
  },
  {
    title: '借出时间',
    dataIndex: 'borrow_time',
    key: 'borrow_time',
    align: 'center'
  },
  {
    title: '应还时间',
    dataIndex: 'expect_time',
    key: 'expect_time',
    align: 'center'
  },
  {
    title: '延期申请',
    dataIndex: 'delay_request_status',
    key: 'delay_request_status',
    align: 'center',
    scopedSlots: {customRender: 'delayRequestStatus'}
  },
  {
    title: '操作',
    dataIndex: 'action',
    align: 'center',
    fixed: 'right',
    width: 140,
    scopedSlots: {customRender: 'operation'}
  }
]

export default {
  name: 'Borrow',
  data() {
    return {
      loading: false,
      selectedRowKeys: [],
      columns,
      data: [],
      delayModalVisible: false,
      delayRecord: null,
      approvedDelayDays: 7,
      pageSize: 10,
      page: 1
    }
  },
  methods: {
    getList() {
      this.loading = true
      listApi().then(res => {
        this.loading = false
        res.data.forEach((item, index) => {
          item.index = index + 1
        })
        this.data = res.data
        console.log(res)
      })
    },
    rowSelection() {
      return {
        onChange: (selectedRowKeys, selectedRows) => {
          this.selectedRowKeys = selectedRowKeys
        }
      }
    },
    getDelayStatusText (record) {
      if (record.delay_request_status === '1') {
        return `待审批 ${record.request_delay_days || 0}天`
      }
      if (record.delay_request_status === '2') {
        return `已批准 ${record.approved_delay_days || 0}天`
      }
      if (record.delay_request_status === '3') {
        return '已驳回'
      }
      return record.delayed ? '已延期' : '无申请'
    },
    getDelayStatusColor (record) {
      if (record.delay_request_status === '1') return 'orange'
      if (record.delay_request_status === '2') return 'green'
      if (record.delay_request_status === '3') return 'red'
      return record.delayed ? 'blue' : 'default'
    },
    // 还书
    handleReturn(record) {
      const that = this
      this.$confirm({
        title: '确定还书?',
        onOk() {
          returnBookApi({
            id: record.id
          }, {
            book: record.book,
            status: '2'
          }).then(res => {
            that.$message.success('还书成功')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '还书失败')
          })
        }
      })
    },
    // 延期
    handleDelay (record) {
      this.delayRecord = record
      this.approvedDelayDays = record.request_delay_days > 0 ? record.request_delay_days : 7
      this.delayModalVisible = true
    },
    closeDelayModal () {
      this.delayModalVisible = false
      this.delayRecord = null
      this.approvedDelayDays = 7
    },
    submitDelayApproval () {
      if (!this.delayRecord) {
        return
      }
      delayApi({
        id: this.delayRecord.id
      }, {
        action: 'approve',
        approved_delay_days: this.approvedDelayDays
      }).then(res => {
        this.$message.success(res.msg || '延期处理成功')
        this.closeDelayModal()
        this.getList()
      }).catch(err => {
        this.$message.error(err.msg || '延期处理失败')
      })
    },
    handleRejectDelay (record) {
      const that = this
      this.$confirm({
        title: '确定驳回延期申请?',
        onOk () {
          delayApi({
            id: record.id
          }, {
            action: 'reject'
          }).then(res => {
            that.$message.success(res.msg || '已驳回')
            that.getList()
          }).catch(err => {
            that.$message.error(err.msg || '处理失败')
          })
        }
      })
    }
  },
  mounted() {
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

.delay-form-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.delay-tip {
  color: #666;
}
</style>
