import request from '@/utils/request'

export function addDevice(data) {
  return request({
    url: '/v1/devices/nanoguan',
    method: 'post',
    data
  })
}

export function getDevices(params) {
  return request({
    url: '/v1/devices',
    method: 'get',
    params
  })
}

export function getDeviceStats() {
  return request({
    url: '/v1/devices/stats',
    method: 'get'
  })
}

export function getZabbixHosts(params) {
  return request({
    url: '/v1/devices/hosts',
    method: 'get',
    params
  })
}

export function getZabbixProblems(params) {
  return request({
    url: '/v1/devices/problems',
    method: 'get',
    params
  })
}
