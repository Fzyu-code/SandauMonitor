import request from '@/utils/request'

export function getAlerts(params) {
  return request({
    url: '/v1/alerts',
    method: 'get',
    params
  })
}

export function getAlertSolutions(alertId) {
  return request({
    url: `/v1/alerts/${alertId}/solutions`,
    method: 'get'
  })
}

export function acknowledgeAlert(alertId) {
  return request({
    url: `/v1/alerts/${alertId}/ack`,
    method: 'post'
  })
}

export function unacknowledgeAlert(alertId) {
  return request({
    url: `/v1/alerts/${alertId}/unack`,
    method: 'post'
  })
}
