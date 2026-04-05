import axios from '@/utils/request.js'

const api = {
  listApi: '/myapp/admin/community/list',
  deleteApi: '/myapp/admin/community/delete'
}

export const listApi = function (params) {
  return axios({
    url: api.listApi,
    method: 'get',
    params
  })
}

export const deleteApi = function (params) {
  return axios({
    url: api.deleteApi,
    method: 'post',
    params
  })
}