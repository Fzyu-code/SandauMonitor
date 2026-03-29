import request from '@/utils/request'

export function getKnowledgeList(params) {
  return request({
    url: '/v1/kb',
    method: 'get',
    params
  })
}

export function createKnowledge(data) {
  return request({
    url: '/v1/kb',
    method: 'post',
    data
  })
}

export function updateKnowledge(id, data) {
  return request({
    url: `/v1/kb/${id}`,
    method: 'put',
    data
  })
}

export function deleteKnowledge(id) {
  return request({
    url: `/v1/kb/${id}`,
    method: 'delete'
  })
}
