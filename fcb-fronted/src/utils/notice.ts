import DOMPurify from 'dompurify'

const NOTICE_ALLOWED_TAGS = [
  'a',
  'b',
  'strong',
  'em',
  'i',
  'u',
  'span',
  'br',
  'p',
  'div',
  'ul',
  'ol',
  'li'
]

const NOTICE_ALLOWED_ATTR = ['href', 'target', 'rel', 'title']

export function escapeNoticeText(text: string): string {
  return String(text ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

/**
 * 后台配置的系统通知正文允许使用简单 HTML（默认带 GitHub 链接），
 * 在上屏前统一净化：仅保留链接/加粗/换行等安全标签，换行转为 <br>。
 */
export function sanitizeNoticeHtml(html: string): string {
  const withBreaks = String(html ?? '').replace(/\r?\n/g, '<br>')
  return DOMPurify.sanitize(withBreaks, {
    ALLOWED_TAGS: NOTICE_ALLOWED_TAGS,
    ALLOWED_ATTR: NOTICE_ALLOWED_ATTR,
    ALLOWED_URI_REGEXP:
      /^(?:(?:(?:f|ht)tps?|mailto|tel):|[^a-z]|[a-z+.-]+(?:[^a-z+.-:]|$))/i
  })
}
