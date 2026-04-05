
import defaultBookCover from '@/assets/images/demo.jpg'

/**
 * 触发 window.resize
 */
export function triggerWindowResizeEvent () {
  const event = document.createEvent('HTMLEvents')
  event.initEvent('resize', true, true)
  event.eventType = 'message'
  window.dispatchEvent(event)
}

export function handleScrollHeader (callback) {
  let timer = 0

  let beforeScrollTop = window.pageYOffset
  callback = callback || function () {}
  window.addEventListener(
    'scroll',
    event => {
      clearTimeout(timer)
      timer = setTimeout(() => {
        let direction = 'up'
        const afterScrollTop = window.pageYOffset
        const delta = afterScrollTop - beforeScrollTop
        if (delta === 0) {
          return false
        }
        direction = delta > 0 ? 'down' : 'up'
        callback(direction)
        beforeScrollTop = afterScrollTop
      }, 50)
    },
    false
  )
}

export function isIE () {
  const bw = window.navigator.userAgent
  const compare = (s) => bw.indexOf(s) >= 0
  const ie11 = (() => 'ActiveXObject' in window)()
  return compare('MSIE') || ie11
}

/**
 * Remove loading animate
 * @param id parent element id or class
 * @param timeout
 */
export function removeLoadingAnimate (id = '', timeout = 1500) {
  if (id === '') {
    return
  }
  setTimeout(() => {
    document.body.removeChild(document.getElementById(id))
  }, timeout)
}

export function scorePassword (pass) {
  let score = 0
  if (!pass) {
    return score
  }
  // award every unique letter until 5 repetitions
  const letters = {}
  for (let i = 0; i < pass.length; i++) {
    letters[pass[i]] = (letters[pass[i]] || 0) + 1
    score += 5.0 / letters[pass[i]]
  }

  // bonus points for mixing it up
  const variations = {
    digits: /\d/.test(pass),
    lower: /[a-z]/.test(pass),
    upper: /[A-Z]/.test(pass),
    nonWords: /\W/.test(pass)
  }

  let variationCount = 0
  for (var check in variations) {
    variationCount += (variations[check] === true) ? 1 : 0
  }
  score += (variationCount - 1) * 10

  return parseInt(score)
}

/**
 * 数组格式化
 * @param value
 * @returns {string}
 */
export function numberFormat (value) {
  if (!value) {
    return '0'
  }
  const intPartFormat = value.toString().replace(/(\d)(?=(?:\d{3})+$)/g, '$1,') // 将整数部分逢三一断
  return intPartFormat
}

export function normalizeCoverUrl (cover, baseUrl) {
  if (!cover) {
    return ''
  }

  const rawCover = String(cover).trim()
  let decodedCover = rawCover

  try {
    decodedCover = decodeURIComponent(rawCover)
  } catch (error) {
    decodedCover = rawCover
  }

  if (/^https?:\/\//i.test(decodedCover)) {
    return decodedCover
  }

  const normalizedBaseUrl = (baseUrl || '').replace(/\/$/, '')
  const normalizedPath = decodedCover.startsWith('/') ? decodedCover : `/${decodedCover}`
  return normalizedBaseUrl ? `${normalizedBaseUrl}${normalizedPath}` : normalizedPath
}

export function normalizeBookCover (book, baseUrl) {
  if (book && book.cover) {
    book.cover = normalizeCoverUrl(book.cover, baseUrl)
  }
  return book
}

export function normalizeBookCoverList (books, baseUrl) {
  return (books || []).map(book => normalizeBookCover(book, baseUrl))
}

export function handleCoverLoadError (event) {
  if (!event || !event.target) {
    return
  }

  if (event.target.src !== defaultBookCover) {
    event.target.src = defaultBookCover
  }
  event.target.onerror = null
}
