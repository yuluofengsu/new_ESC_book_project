/**
 * api
 */
import axios from 'axios'
import storage from 'store'
import {ADMIN_TOKEN, BASE_URL} from '@/store/constants'
import request from '@/utils/request.js'

const api = {
  listApi: '/myapp/admin/book/list',
  exportApi: '/myapp/admin/book/export',
  createApi: '/myapp/admin/book/create',
  deleteApi: '/myapp/admin/book/delete',
  updateApi: '/myapp/admin/book/update'
}

/**
 * 列表
 */
export const listApi = function (data) {
  return request({
    url: api.listApi,
    method: 'get',
    params: data
  })
}

export const exportApi = function (params) {
  return axios({
    url: BASE_URL + api.exportApi,
    method: 'get',
    params: params,
    headers: {
      ADMINTOKEN: storage.get(ADMIN_TOKEN)
    },
    responseType: 'blob'
  })
}

/**
 * 新建
 */
export const createApi = function (data) {
  return request({
    url: api.createApi,
    method: 'post',
    headers: {
      'Content-Type': 'application/form-data'
    },
    data: data
  })
}

/**
 * 删除
 */
export const deleteApi = function (params) {
  return request({
    url: api.deleteApi,
    method: 'post',
    params: params
  })
}
/**
 * 更新
 */
export const updateApi = function (params, data) {
  return request({
    url: api.updateApi,
    method: 'post',
    headers: {
      'Content-Type': 'application/form-data'
    },
    params: params,
    data: data
  })
}
