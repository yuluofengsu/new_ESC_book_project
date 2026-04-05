<template>
  <div class="content-list">
    <div class="list-title">我的借阅</div>
    <a-modal
      title="申请延期"
      :visible="delayModalVisible"
      @ok="submitDelayRequest"
      @cancel="closeDelayModal"
      ok-text="提交申请"
      cancel-text="取消"
    >
      <div class="delay-form-row">
        <span class="delay-label">申请延期天数</span>
        <a-input-number v-model="delayDays" :min="1" :max="365" style="width: 100%;" />
      </div>
    </a-modal>
    <a-tabs default-active-key="1" @change="onTabChange">
      <a-tab-pane key="1" tab="全部">
      </a-tab-pane>
      <a-tab-pane key="2" tab="在借">
      </a-tab-pane>
      <a-tab-pane key="3" tab="已还">
      </a-tab-pane>
    </a-tabs>
    <a-spin :spinning="loading" style="min-height: 200px;">
      <div class="list-content">
      <div class="order-item-view" v-for="(item, index) in borrowData" :key="index">
        <div class="header flex-view">
          <div class="left">
            <span class="text">借阅ID</span>
            <span class="num mg-4">#</span>
            <span class="num">{{item.id}}</span>
          </div>
          <div class="right">
            <a-popconfirm
              v-if="item.status==='1'"
              title="确定还书？"
              ok-text="是"
              cancel-text="否"
              @confirm="handleReturn(item)"
            >
              <a-button type="primary" size="small" style="margin-right: 24px;">还书</a-button>
            </a-popconfirm>
            <a-button
              v-if="item.status==='1'"
              size="small"
              style="margin-right: 24px;"
              :disabled="item.delayed || item.delay_request_status === '1'"
              @click="openDelayModal(item)"
            >
              {{ getDelayButtonText(item) }}
            </a-button>
            <span class="text">状态</span>
            <span class="state">{{item.status==='1'? '在借':'已还'}}</span>
          </div>
        </div>
        <div class="content flex-view">
          <div class="left-list">
            <div class="list-item flex-view">
              <img :src="item.cover" class="book-img" @error="handleCoverError">
              <div class="detail flex-between flex-view">
                <div class="flex-between flex-top flex-view">
                  <h2 class="name">{{item.title}}</h2>
                  <span class="count">1本</span>
                </div>
                <div class="flex-between flex-center flex-view">
                  <span class="type">纸质书</span>
                  <span class="price"></span>
                </div>
              </div>
            </div>
          </div>
          <div class="right-info">
            <p class="title">借入时间</p>
            <p class="name">{{item.borrow_time}}</p>
            <p class="title">到期时间</p>
            <p class="text">{{item.expect_time}}
            </p>
            <p class="title">延期状态</p>
            <p class="text">{{ getDelayStatusText(item) }}</p>
          </div>
        </div>
        <div class="bottom flex-view">
          <div class="left">
            <span class="text">共1本</span>
            <span class="open" @click="handleDetail(item.book)">图书详情</span>
          </div>
        </div>
      </div>
    </div>
    </a-spin>
  </div>
</template>

<script>
import {listApi, returnBookApi, delayApi} from '@/api/index/borrow'
import {handleCoverLoadError, normalizeBookCoverList} from '@/utils/util'

export default {
  name: 'BorrowView',
  data () {
    return {
      loading: false,
      borrowData: [],
      borrowStatus: '',
      delayModalVisible: false,
      delayDays: 7,
      delayRecord: null
    }
  },
  mounted () {
    this.getBorrowList()
  },
  methods: {
    onTabChange (key) {
      console.log(key)
      if (key === '1') {
        this.borrowStatus = ''
      }
      if (key === '2') {
        this.borrowStatus = '1'
      }
      if (key === '3') {
        this.borrowStatus = '2'
      }
      this.getBorrowList()
    },
    getBorrowList () {
      this.loading = true
      let userId = this.$store.state.user.userId

      listApi({userId: userId, borrowStatus: this.borrowStatus}).then(res => {
        this.borrowData = normalizeBookCoverList(res.data, this.$BASE_URL)
        this.loading = false
      }).catch(err => {
        console.log(err)
        this.loading = false
      })
    },
    handleReturn (item) {
      returnBookApi({id: item.id}, {book: item.book}).then(res => {
        this.getBorrowList()
        this.$message.success('还书成功')
      }).catch(err => {
        console.log(err)
      })
    },
    openDelayModal (item) {
      this.delayRecord = item
      this.delayDays = item.request_delay_days > 0 ? item.request_delay_days : 7
      this.delayModalVisible = true
    },
    closeDelayModal () {
      this.delayModalVisible = false
      this.delayRecord = null
      this.delayDays = 7
    },
    submitDelayRequest () {
      if (!this.delayRecord) {
        return
      }
      delayApi({id: this.delayRecord.id}, {delay_days: this.delayDays}).then(res => {
        this.$message.success(res.msg || '延期申请已提交')
        this.closeDelayModal()
        this.getBorrowList()
      }).catch(err => {
        this.$message.error(err.msg || '延期申请失败')
      })
    },
    getDelayStatusText (item) {
      if (item.delay_request_status === '1') {
        return `待审批，申请 ${item.request_delay_days || 0} 天`
      }
      if (item.delay_request_status === '2') {
        return `已批准，延期 ${item.approved_delay_days || 0} 天`
      }
      if (item.delay_request_status === '3') {
        return `已驳回，申请 ${item.request_delay_days || 0} 天`
      }
      return item.delayed ? '已延期' : '未申请'
    },
    getDelayButtonText (item) {
      if (item.delayed) {
        return '已延期'
      }
      if (item.delay_request_status === '1') {
        return '审批中'
      }
      return '申请延期'
    },
    handleDetail (bookId) {
      // 跳转新页面
      let text = this.$router.resolve({name: 'detail', query: {id: bookId}})
      window.open(text.href, '_blank')
    },
    handleCoverError (event) {
      handleCoverLoadError(event)
    },
  }
}
</script>
<style scoped lang="less">
.flex-view {
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
}

.content-list {
  -webkit-box-flex: 1;
  -ms-flex: 1;
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    line-height: 24px;
    height: 24px;
    margin-bottom: 4px;
  }
}

.delay-form-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.delay-label {
  font-size: 14px;
  color: #333;
}

.order-item-view {
  background: #f7f9fb;
  border-radius: 4px;
  padding: 16px;
  margin-top: 12px;

  .header {
    border-bottom: 1px solid #cedce4;
    padding-bottom: 12px;
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;
    font-size: 14px;

    .text {
      color: #6f6f6f;
    }

    .mg-4 {
      margin-left: 4px;
    }

    .num {
      font-weight: 500;
      color: #152844;
    }

    .num {
      font-weight: 500;
      color: #152844;
    }

    .time {
      margin-left: 16px;
      color: #a1adc5;
    }

    .state {
      color: #ff7b31;
      font-weight: 600;
      margin-left: 10px;
    }
  }

  .content {
    padding: 12px 0;
    overflow: hidden;

    .left-list {
      overflow: hidden;
      height: 132px;
      -webkit-box-flex: 2;
      -ms-flex: 2;
      flex: 2;
      padding-right: 16px;

      .list-item {
        height: 60px;
        margin-bottom: 12px;
        overflow: hidden;
        cursor: pointer;
      }

      .book-img {
        width: 48px;
        height: 100%;
        margin-right: 12px;
      }

      .detail {
        -webkit-box-flex: 1;
        -ms-flex: 1;
        flex: 1;
        -webkit-box-orient: vertical;
        -webkit-box-direction: normal;
        -ms-flex-direction: column;
        flex-direction: column;
      }

      .flex-between {
        -webkit-box-pack: justify;
        -ms-flex-pack: justify;
        justify-content: space-between;
      }

      .flex-between {
        -webkit-box-pack: justify;
        -ms-flex-pack: justify;
        justify-content: space-between;
      }

      .flex-top {
        -webkit-box-align: start;
        -ms-flex-align: start;
        align-items: flex-start;
      }

      .name {
        color: #152844;
        font-weight: 600;
        font-size: 14px;
        line-height: 18px;
      }

      .count {
        color: #484848;
        font-size: 12px;
      }

      .flex-between {
        -webkit-box-pack: justify;
        -ms-flex-pack: justify;
        justify-content: space-between;
      }

      .flex-center {
        -webkit-box-align: center;
        -ms-flex-align: center;
        align-items: center;
      }

      .type {
        color: #6f6f6f;
        font-size: 12px;
      }

      .price {
        color: #ff7b31;
        font-weight: 600;
        font-size: 14px;
      }
    }

    .right-info {
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      border-left: 1px solid #cedce4;
      padding-left: 12px;
      line-height: 22px;
      font-size: 14px;

      .title {
        color: #6f6f6f;
      }

      .name {
        color: #152844;
      }

      .text {
        color: #484848;
      }

      .mg {
        margin-bottom: 4px;
      }
    }
  }

  .bottom {
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    border-top: 1px solid #cedce4;
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;
    font-size: 14px;
    padding-top: 14px;

    .text {
      color: #6f6f6f;
    }

    .open {
      color: #4684e2;
      margin-left: 8px;
      cursor: pointer;
    }

    .right {
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;
    }

    .text {
      color: #6f6f6f;
    }

    .num {
      color: #152844;
      margin: 0 40px 0 8px;
    }

    .money {
      font-weight: 600;
      font-size: 18px;
      color: #ff7b31;
      margin-left: 8px;
    }
  }

}

.order-item-view:first-child {
  margin-top: 16px;
}

</style>
