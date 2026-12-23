"""Setup wizard: form parsing rules and the two admin-facing HTML pages.

Pure presentation/logic — no router here; routes live in apps.base.pages.
"""
import html
from urllib.parse import parse_qs

from typing import Any

from fastapi import Request
from fastapi.responses import HTMLResponse

from core.settings import DEFAULT_CONFIG, get_upload_size_limit, settings
from core.utils import CODE_GENERATE_ALIASES
from core.version import APP_VERSION


CODE_GENERATE_OPTIONS = [
    ("number", "数字"),
    ("letter", "字母"),
    ("lower", "小写字母"),
    ("secret", "随机字符"),
]


FILE_SIZE_UNITS = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}
SAVE_TIME_UNITS = {
    "second": 1,
    "minute": 60,
    "hour": 3600,
    "day": 86400,
    "week": 7 * 86400,
    "month": 30 * 86400,
    "year": 365 * 86400,
}
SAVE_TIME_FOREVER = "forever"
EXPIRE_STYLE_OPTIONS = [
    ("day", "按天"),
    ("hour", "按小时"),
    ("minute", "按分钟"),
    ("week", "按周"),
    ("month", "按月"),
    ("year", "按年"),
    ("forever", "永久"),
    ("count", "按取件次数"),
    ("custom", "自定义时长"),
]

# 初始化页为服务端渲染的独立 HTML，不加载 Vue 前端，这里内联一套与
# fcb-fronted 的 ModernSelect 一致的弹层下拉增强（原生 select 仍作为唯一数据源）。
SETUP_SELECT_CSS = """
    .ms-root {
      position: relative;
      min-width: 0;
    }
    .ms-root > select {
      position: absolute;
      width: 1px;
      height: 1px;
      margin: -1px;
      padding: 0;
      border: 0;
      overflow: hidden;
      clip: rect(0 0 0 0);
      white-space: nowrap;
      opacity: 0;
      pointer-events: none;
    }
    .ms-trigger {
      display: flex;
      width: 100%;
      height: 34px;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin: 0;
      padding: 0 10px;
      border: 1px solid var(--line);
      border-radius: 10px;
      background: rgba(255, 255, 255, .84);
      color: var(--text);
      font: inherit;
      font-size: 13px;
      text-align: left;
      cursor: pointer;
      outline: none;
      transition: border-color .2s ease, box-shadow .2s ease, background-color .2s ease;
    }
    .ms-trigger:hover {
      border-color: var(--line-strong);
      background: #fff;
    }
    .ms-trigger:focus-visible,
    .ms-trigger[aria-expanded="true"] {
      border-color: #a1a1aa;
      background: #fff;
      box-shadow: 0 10px 22px -12px rgba(24, 24, 27, .2), 0 0 0 3px rgba(24, 24, 27, .06);
    }
    .ms-trigger:disabled {
      cursor: not-allowed;
      opacity: .6;
    }
    .ms-value {
      min-width: 0;
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .ms-chevron {
      width: 14px;
      height: 14px;
      flex: 0 0 auto;
      opacity: .55;
      transition: transform .2s ease;
    }
    .ms-trigger[aria-expanded="true"] .ms-chevron {
      transform: rotate(180deg);
    }
    .ms-menu {
      position: fixed;
      z-index: 9999;
      padding: 6px;
      overflow-y: auto;
      border: 1px solid rgba(228, 228, 231, .9);
      border-radius: 12px;
      background: rgba(255, 255, 255, .96);
      color: var(--text);
      box-shadow: 0 20px 45px -16px rgba(24, 24, 27, .28), 0 4px 12px -4px rgba(24, 24, 27, .08);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      outline: none;
    }
    .ms-menu.is-open {
      animation: ms-pop .14s ease;
    }
    @keyframes ms-pop {
      from { opacity: 0; transform: translateY(-4px) scale(.985); }
      to { opacity: 1; transform: none; }
    }
    .ms-option {
      display: flex;
      width: 100%;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin: 0;
      padding: 8px 10px;
      border: 0;
      border-radius: 8px;
      background: transparent;
      color: #3f3f46;
      font: inherit;
      font-size: 13px;
      text-align: left;
      cursor: pointer;
      transition: background-color .1s ease, color .1s ease;
    }
    .ms-option.is-active {
      background: #f4f4f5;
      color: #18181b;
    }
    .ms-option.is-selected {
      background: #f4f4f5;
      color: #09090b;
      font-weight: 600;
    }
    .ms-option:disabled {
      cursor: not-allowed;
      opacity: .4;
    }
    .ms-option-label {
      min-width: 0;
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .ms-check {
      width: 15px;
      height: 15px;
      flex: 0 0 auto;
      opacity: 0;
    }
    .ms-option.is-selected .ms-check {
      opacity: 1;
    }
"""

SETUP_SELECT_JS = """
  (function () {
    var selects = Array.prototype.slice.call(document.querySelectorAll('select'));
    if (!selects.length) return;

    var openItem = null;
    var uid = 0;
    var CHEVRON = '<svg class="ms-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
    var CHECK = '<svg class="ms-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';

    function closeMenu(item, restoreFocus) {
      if (!item || !item.isOpen) return;
      item.isOpen = false;
      item.activeIndex = -1;
      item.trigger.setAttribute('aria-expanded', 'false');
      item.menu.removeAttribute('aria-activedescendant');
      item.menu.hidden = true;
      item.menu.classList.remove('is-open');
      if (openItem === item) openItem = null;
      if (restoreFocus) item.trigger.focus();
    }

    function positionMenu(item) {
      var rect = item.trigger.getBoundingClientRect();
      var gap = 6;
      var width = Math.min(Math.max(rect.width, 160), window.innerWidth - 16);
      var left = Math.min(Math.max(8, rect.left), window.innerWidth - width - 8);
      var estimatedHeight = Math.min(item.options.length * 36 + 12, 300);
      var spaceBelow = window.innerHeight - rect.bottom - gap - 8;
      var spaceAbove = rect.top - gap - 8;
      var openUp = spaceBelow < estimatedHeight && spaceAbove > spaceBelow;
      var maxHeight = Math.max(120, Math.min(300, openUp ? spaceAbove : spaceBelow));
      var style = item.menu.style;
      style.left = left + 'px';
      style.width = width + 'px';
      style.maxHeight = maxHeight + 'px';
      if (openUp) {
        style.top = 'auto';
        style.bottom = (window.innerHeight - rect.top + gap) + 'px';
      } else {
        style.bottom = 'auto';
        style.top = (rect.bottom + gap) + 'px';
      }
    }

    function updateActive(item) {
      item.optionEls.forEach(function (el, index) {
        var active = index === item.activeIndex;
        el.classList.toggle('is-active', active);
        if (active) {
          item.menu.setAttribute('aria-activedescendant', el.id);
          el.scrollIntoView({ block: 'nearest' });
        }
      });
    }

    function setActive(item, start) {
      var total = item.options.length;
      if (!total) return;
      for (var i = 0; i < total; i += 1) {
        var index = ((start + i) % total + total) % total;
        if (!item.options[index].disabled) {
          item.activeIndex = index;
          updateActive(item);
          return;
        }
      }
    }

    function moveActive(item, step) {
      if (!item.options.length) return;
      var start = item.activeIndex < 0 ? (step >= 0 ? -1 : 0) : item.activeIndex;
      setActive(item, start + step);
    }

    function syncSelected(item) {
      var value = item.select.value;
      var selectedOption = item.select.options[item.select.selectedIndex];
      item.valueEl.textContent = selectedOption ? selectedOption.text : '';
      item.optionEls.forEach(function (el, index) {
        var selected = item.options[index].value === value;
        el.classList.toggle('is-selected', selected);
        el.setAttribute('aria-selected', selected ? 'true' : 'false');
      });
    }

    function applySelection(item, index) {
      var option = item.options[index];
      if (!option || option.disabled) return;
      if (item.select.value !== option.value) {
        item.select.value = option.value;
        item.select.dispatchEvent(new Event('change', { bubbles: true }));
      }
      syncSelected(item);
      closeMenu(item, true);
    }

    function openMenu(item) {
      if (item.select.disabled || item.isOpen) return;
      if (openItem) closeMenu(openItem, false);
      item.isOpen = true;
      openItem = item;
      item.trigger.setAttribute('aria-expanded', 'true');
      item.menu.hidden = false;
      item.menu.classList.remove('is-open');
      void item.menu.offsetWidth;
      item.menu.classList.add('is-open');
      positionMenu(item);
      var selectedIndex = -1;
      for (var i = 0; i < item.options.length; i += 1) {
        if (item.options[i].value === item.select.value && !item.options[i].disabled) {
          selectedIndex = i;
          break;
        }
      }
      setActive(item, selectedIndex >= 0 ? selectedIndex : 0);
      item.menu.focus();
    }

    function onTriggerKeydown(item, event) {
      if (event.key === 'Escape' && item.isOpen) {
        event.preventDefault();
        closeMenu(item, true);
        return;
      }
      if (item.select.disabled) return;
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        openMenu(item);
      }
    }

    function onMenuKeydown(item, event) {
      switch (event.key) {
        case 'ArrowDown':
          event.preventDefault();
          moveActive(item, 1);
          break;
        case 'ArrowUp':
          event.preventDefault();
          moveActive(item, -1);
          break;
        case 'Home':
          event.preventDefault();
          setActive(item, 0);
          break;
        case 'End':
          event.preventDefault();
          setActive(item, item.options.length - 1);
          break;
        case 'Enter':
        case ' ':
          event.preventDefault();
          if (item.activeIndex >= 0) applySelection(item, item.activeIndex);
          break;
        case 'Escape':
          event.preventDefault();
          closeMenu(item, true);
          break;
        case 'Tab':
          closeMenu(item, false);
          break;
        default:
          break;
      }
    }

    function enhance(select) {
      var root = document.createElement('div');
      root.className = 'ms-root';
      select.parentNode.insertBefore(root, select);
      root.appendChild(select);

      var id = 'ms-menu-' + (++uid);
      var trigger = document.createElement('button');
      trigger.type = 'button';
      trigger.className = 'ms-trigger';
      trigger.setAttribute('role', 'combobox');
      trigger.setAttribute('aria-haspopup', 'listbox');
      trigger.setAttribute('aria-expanded', 'false');
      trigger.setAttribute('aria-controls', id);
      if (select.disabled) trigger.disabled = true;

      var labelText = select.getAttribute('aria-label') || '';
      if (select.id) {
        var label = document.querySelector('label[for="' + select.id + '"]');
        if (label) labelText = labelText || label.textContent.replace(/\\s+/g, ' ').trim();
      }
      if (labelText) trigger.setAttribute('aria-label', labelText);

      var valueEl = document.createElement('span');
      valueEl.className = 'ms-value';
      trigger.appendChild(valueEl);
      trigger.insertAdjacentHTML('beforeend', CHEVRON);
      root.appendChild(trigger);

      var menu = document.createElement('div');
      menu.className = 'ms-menu';
      menu.id = id;
      menu.hidden = true;
      menu.setAttribute('role', 'listbox');
      menu.setAttribute('tabindex', '-1');

      var options = [];
      var optionEls = [];
      Array.prototype.forEach.call(select.options, function (option, index) {
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'ms-option';
        btn.id = id + '-opt-' + index;
        btn.setAttribute('role', 'option');
        btn.setAttribute('aria-selected', 'false');
        if (option.disabled) btn.disabled = true;
        var text = document.createElement('span');
        text.className = 'ms-option-label';
        text.textContent = option.text;
        btn.appendChild(text);
        btn.insertAdjacentHTML('beforeend', CHECK);
        menu.appendChild(btn);
        options.push({ value: option.value, label: option.text, disabled: option.disabled });
        optionEls.push(btn);
      });
      document.body.appendChild(menu);

      var item = {
        select: select,
        root: root,
        trigger: trigger,
        valueEl: valueEl,
        menu: menu,
        options: options,
        optionEls: optionEls,
        isOpen: false,
        activeIndex: -1
      };

      optionEls.forEach(function (btn, index) {
        btn.addEventListener('click', function () { applySelection(item, index); });
        btn.addEventListener('mouseenter', function () {
          if (item.options[index].disabled) return;
          item.activeIndex = index;
          updateActive(item);
        });
      });

      select.setAttribute('tabindex', '-1');
      select.setAttribute('aria-hidden', 'true');

      if (select.id) {
        var labelEl = document.querySelector('label[for="' + select.id + '"]');
        if (labelEl) {
          labelEl.addEventListener('click', function (event) {
            event.preventDefault();
            trigger.focus();
            if (item.isOpen) closeMenu(item, true);
            else openMenu(item);
          });
        }
      }

      trigger.addEventListener('click', function () {
        if (item.isOpen) closeMenu(item, true);
        else openMenu(item);
      });
      trigger.addEventListener('keydown', function (event) {
        onTriggerKeydown(item, event);
      });
      menu.addEventListener('keydown', function (event) {
        onMenuKeydown(item, event);
      });
      select.addEventListener('change', function () {
        syncSelected(item);
      });

      syncSelected(item);
    }

    document.addEventListener('pointerdown', function (event) {
      if (!openItem) return;
      var target = event.target;
      if (openItem.trigger.contains(target) || openItem.menu.contains(target)) return;
      closeMenu(openItem, false);
    }, true);
    window.addEventListener('resize', function () {
      if (openItem) positionMenu(openItem);
    });
    window.addEventListener('scroll', function () {
      if (openItem) positionMenu(openItem);
    }, true);

    selects.forEach(enhance);
  })();
"""


def prefixed_path(path: str) -> str:
    base = str(settings.base_path or "").strip().strip("/")
    return f"/{base}{path}" if base else path


def normalize_public_flag(value) -> int:
    if isinstance(value, str):
        return int(value.strip().lower() in {"1", "true", "on", "yes"})
    return int(bool(value))


def build_public_config() -> dict:
    return {
        "name": settings.name,
        "description": settings.description,
        "explain": settings.page_explain,
        "upload_size": settings.upload_size,
        "guest_upload_size": get_upload_size_limit(False),
        "admin_upload_size": get_upload_size_limit(True),
        "allowed_file_types": settings.allowed_file_types,
        "expire_style": settings.expire_style,
        "enable_chunk": settings.enable_chunk,
        "open_upload": settings.open_upload,
        "notify_title": settings.notify_title,
        "notify_content": settings.notify_content,
        "show_admin_address": normalize_public_flag(settings.show_admin_addr),
        "default_theme_skin": settings.default_theme_skin,
        "default_theme_mode": settings.default_theme_mode,
        "force_default_theme": normalize_public_flag(settings.force_default_theme),
        "file_edit_toggle_style": settings.file_edit_toggle_style,
        "max_save_seconds": settings.max_save_seconds,
        "background": str(settings.background or ""),
    }


def build_public_meta() -> dict:
    return {
        "version": APP_VERSION,
        "api": {
            "legacy_config": prefixed_path("/"),
            "public_config": prefixed_path("/api/v1/config"),
            "health": prefixed_path("/health"),
        },
        "features": {
            "chunk_upload": bool(settings.enable_chunk),
            "guest_upload": bool(settings.open_upload),
            "admin_address_visible": bool(normalize_public_flag(settings.show_admin_addr)),
            "expiration_modes": settings.expire_style,
        },
        "limits": {
            "upload_size": settings.upload_size,
            "allowed_file_types": settings.allowed_file_types,
            "max_save_seconds": settings.max_save_seconds,
            "upload_window_minutes": settings.upload_minute,
            "upload_window_count": settings.upload_count,
        },
    }





def get_form_value(data: dict[str, Any], key: str, default: str = "") -> str:
    value = data.get(key, default)
    if isinstance(value, list):
        value = value[-1] if value else default
    return str(value if value is not None else default)


def get_form_list(data: dict[str, Any], key: str) -> list[str]:
    value = data.get(key, [])
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    if value:
        return [str(value)]
    return []


def normalize_bool_field(data: dict, key: str, default: bool) -> bool:
    if key not in data:
        return default
    return get_form_value(data, key).lower() in {"1", "true", "on", "yes"}


def parse_int_field(
    data: dict[str, Any],
    key: str,
    default: int,
    label: str,
    min_value: int = 0,
    max_value: int | None = None,
) -> int:
    raw_value = get_form_value(data, key, str(default)).strip()
    try:
        value = int(raw_value)
    except ValueError:
        raise ValueError(f"{label} 必须是整数")
    if value < min_value:
        raise ValueError(f"{label} 不能小于 {min_value}")
    if max_value is not None and value > max_value:
        raise ValueError(f"{label} 不能大于 {max_value}")
    return value


def parse_allowed_file_types(value: str) -> list[str]:
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or ["*"]


def parse_setup_options(data: dict) -> dict:
    upload_size_unit = get_form_value(data, "upload_size_unit", "MB").upper()
    if upload_size_unit not in FILE_SIZE_UNITS:
        raise ValueError("文件大小单位不正确")
    upload_size_value = parse_int_field(
        data, "upload_size_value", 10, "文件大小限制", min_value=1
    )

    save_time_unit = get_form_value(data, "save_time_unit", SAVE_TIME_FOREVER)
    if save_time_unit != SAVE_TIME_FOREVER and save_time_unit not in SAVE_TIME_UNITS:
        raise ValueError("最长保存时间单位不正确")
    save_time_value = parse_int_field(
        data, "save_time_value", 0, "最长保存时间", min_value=0
    )
    max_save_seconds = (
        0
        if save_time_unit == SAVE_TIME_FOREVER
        else save_time_value * SAVE_TIME_UNITS[save_time_unit]
    )

    expire_styles = get_form_list(data, "expire_style")
    valid_expire_styles = {style for style, _label in EXPIRE_STYLE_OPTIONS}
    expire_styles = [style for style in expire_styles if style in valid_expire_styles]
    if not expire_styles:
        raise ValueError("至少需要选择一种过期方式")

    code_generate_type = get_form_value(
        data, "code_generate_type", DEFAULT_CONFIG["code_generate_type"]
    ).strip().lower()
    if code_generate_type not in CODE_GENERATE_ALIASES:
        raise ValueError("提取码类型不正确")
    code_generate_type = CODE_GENERATE_ALIASES[code_generate_type]

    return {
        "allowed_file_types": parse_allowed_file_types(
            get_form_value(data, "allowed_file_types", "*")
        ),
        "code_generate_type": code_generate_type,
        "enable_chunk": int(normalize_bool_field(data, "enable_chunk", False)),
        "error_count": parse_int_field(
            data, "error_count", DEFAULT_CONFIG["error_count"], "取件错误次数限制", 1
        ),
        "error_minute": parse_int_field(
            data, "error_minute", DEFAULT_CONFIG["error_minute"], "取件错误检测窗口", 1
        ),
        "login_count": parse_int_field(
            data, "login_count", DEFAULT_CONFIG["login_count"], "登录失败次数限制", 1
        ),
        "login_minute": parse_int_field(
            data, "login_minute", DEFAULT_CONFIG["login_minute"], "登录失败检测窗口", 1
        ),
        "expire_style": expire_styles,
        "max_save_seconds": max_save_seconds,
        "open_upload": int(normalize_bool_field(data, "open_upload", True)),
        "upload_count": parse_int_field(
            data, "upload_count", DEFAULT_CONFIG["upload_count"], "上传次数限制", 1
        ),
        "upload_minute": parse_int_field(
            data, "upload_minute", DEFAULT_CONFIG["upload_minute"], "上传检测窗口", 1
        ),
        "upload_size": upload_size_value * FILE_SIZE_UNITS[upload_size_unit],
    }

def build_expire_style_inputs(selected_styles: list[str]) -> str:
    inputs = []
    selected = set(selected_styles)
    for style, label in EXPIRE_STYLE_OPTIONS:
        checked = " checked" if style in selected else ""
        inputs.append(
            f'<label class="check"><input type="checkbox" name="expire_style" value="{style}"{checked}> {label}</label>'
        )
    return "\n        ".join(inputs)

def build_setup_page(error: str = "", form: dict | None = None) -> str:
    form = form or {}
    escaped_error = html.escape(error)
    escaped_site_name = html.escape(
        get_form_value(form, "site_name", DEFAULT_CONFIG["name"])
    )
    escaped_allowed_types = html.escape(get_form_value(form, "allowed_file_types", "*"))
    upload_size_value = html.escape(get_form_value(form, "upload_size_value", "10"))
    upload_size_unit = get_form_value(form, "upload_size_unit", "MB").upper()
    save_time_value = html.escape(get_form_value(form, "save_time_value", "0"))
    save_time_unit = get_form_value(form, "save_time_unit", SAVE_TIME_FOREVER)
    upload_minute = html.escape(
        get_form_value(form, "upload_minute", str(DEFAULT_CONFIG["upload_minute"]))
    )
    upload_count = html.escape(
        get_form_value(form, "upload_count", str(DEFAULT_CONFIG["upload_count"]))
    )
    error_minute = html.escape(
        get_form_value(form, "error_minute", str(DEFAULT_CONFIG["error_minute"]))
    )
    error_count = html.escape(
        get_form_value(form, "error_count", str(DEFAULT_CONFIG["error_count"]))
    )
    login_minute = html.escape(
        get_form_value(form, "login_minute", str(DEFAULT_CONFIG["login_minute"]))
    )
    login_count = html.escape(
        get_form_value(form, "login_count", str(DEFAULT_CONFIG["login_count"]))
    )
    open_upload_checked = (
        " checked" if normalize_bool_field(form, "open_upload", True) else ""
    )
    chunk_checked = (
        " checked" if normalize_bool_field(form, "enable_chunk", False) else ""
    )
    code_generate_type = get_form_value(
        form, "code_generate_type", DEFAULT_CONFIG["code_generate_type"]
    )
    selected_expire_styles = get_form_list(form, "expire_style") or list(
        DEFAULT_CONFIG["expire_style"]
    )
    expire_style_inputs = build_expire_style_inputs(selected_expire_styles)
    size_unit_options = "\n".join(
        f'<option value="{unit}"{" selected" if unit == upload_size_unit else ""}>{unit}</option>'
        for unit in FILE_SIZE_UNITS
    )
    save_time_unit_options = "\n".join(
        f'<option value="{unit}"{" selected" if unit == save_time_unit else ""}>{label}</option>'
        for unit, label in [
            ("second", "秒"),
            ("minute", "分钟"),
            ("hour", "小时"),
            ("day", "天"),
            ("week", "周"),
            ("month", "月"),
            ("year", "年"),
            (SAVE_TIME_FOREVER, "永久（不限制）"),
        ]
    )
    code_type_options = "\n".join(
        f'<option value="{value}"{" selected" if value == code_generate_type else ""}>{label}</option>'
        for value, label in CODE_GENERATE_OPTIONS
    )
    error_block = (
        f'<div class="alert" role="alert">{escaped_error}</div>' if escaped_error else ""
    )
    setup_action = prefixed_path("/setup")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>初始化 FileCodeBox</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f5f5f7;
      --panel: rgba(255, 255, 255, .86);
      --panel-strong: rgba(255, 255, 255, .96);
      --text: #18181b;
      --muted: #71717a;
      --line: rgba(228, 228, 231, .9);
      --line-strong: rgba(212, 212, 216, .95);
      --primary: #18181b;
      --primary-soft: #f4f4f5;
      --danger-bg: #fef2f2;
      --danger: #b91c1c;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 14px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--text);
    }}
    main {{
      width: min(100%, 1040px);
      padding: 14px;
      border: 1px solid rgba(255, 255, 255, .8);
      border-radius: 20px;
      background: rgba(255, 255, 255, .62);
      box-shadow: 0 22px 70px -34px rgba(24, 24, 27, .32);
      backdrop-filter: blur(22px);
    }}
    .setup-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 10px 10px 12px;
    }}
    .brand-mark {{
      flex: 0 0 auto;
      width: 40px;
      height: 40px;
      display: grid;
      place-items: center;
      border-radius: 14px;
      background: #18181b;
      color: #fff;
      font-weight: 800;
      letter-spacing: 0;
      box-shadow: 0 16px 34px -14px rgba(24, 24, 27, .42);
    }}
    .title-wrap {{
      min-width: 0;
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    h1 {{
      margin: 0;
      font-size: 21px;
      line-height: 1.25;
      letter-spacing: 0;
      font-weight: 750;
    }}
    p {{
      margin: 2px 0 0;
      color: var(--muted);
      line-height: 1.35;
      font-size: 13px;
    }}
    form {{
      margin: 0;
      padding: 12px;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: var(--panel);
    }}
    .panel-grid {{
      display: grid;
      grid-template-columns: 1.05fr 1fr 1fr;
      gap: 10px;
    }}
    .panel {{
      min-width: 0;
      padding: 10px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: rgba(255, 255, 255, .68);
    }}
    .panel-wide {{
      grid-column: 1 / -1;
      display: grid;
      grid-template-columns: minmax(0, 1.3fr) minmax(0, .9fr);
      gap: 12px;
      align-items: end;
    }}
    .panel-title {{
      margin: 0 0 2px;
      color: #18181b;
      font-size: 13px;
      font-weight: 760;
    }}
    label {{
      display: block;
      margin: 8px 0 5px;
      font-weight: 650;
      font-size: 12px;
      color: #3f3f46;
    }}
    input, select {{
      width: 100%;
      height: 34px;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 0 10px;
      font: inherit;
      color: var(--text);
      outline: none;
      background: rgba(255, 255, 255, .84);
      transition: border-color .2s ease, box-shadow .2s ease, background-color .2s ease;
    }}
    input:focus, select:focus {{
      border-color: #a1a1aa;
      background: #fff;
      box-shadow: 0 10px 22px -12px rgba(24, 24, 27, .2), 0 0 0 3px rgba(24, 24, 27, .06);
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px 12px;
    }}
    .full {{ grid-column: 1 / -1; }}
    .span-2 {{ grid-column: span 2; }}
    .row {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 88px;
      gap: 8px;
    }}
    .checks {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 5px;
    }}
    .check {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 36px;
      margin: 0;
      padding: 0 9px;
      border: 1px solid var(--line);
      border-radius: 10px;
      font-weight: 550;
      font-size: 13px;
      color: var(--text);
      white-space: nowrap;
      background: rgba(255, 255, 255, .72);
      transition: border-color .2s ease, background-color .2s ease, box-shadow .2s ease;
    }}
    .check:hover {{
      border-color: var(--line-strong);
      background: #fff;
      box-shadow: 0 8px 20px -8px rgba(0, 0, 0, .1);
    }}
    .check input {{
      width: 16px;
      height: 16px;
      padding: 0;
      box-shadow: none;
    }}
    .section-title {{
      display: none;
    }}
    .help {{
      margin: 4px 0 0;
      font-size: 12px;
      color: var(--muted);
    }}
    .alert {{
      margin-bottom: 8px;
      padding: 9px 12px;
      border-radius: 12px;
      background: var(--danger-bg);
      color: var(--danger);
      font-size: 13px;
    }}
    button[type="submit"] {{
      width: 100%;
      height: 38px;
      margin-top: 12px;
      border: 0;
      border-radius: 12px;
      background: var(--primary);
      color: white;
      font: inherit;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 16px 34px -14px rgba(24, 24, 27, .42);
      transition: background-color .2s ease, box-shadow .2s ease;
    }}
    button[type="submit"]:hover {{
      background: #27272a;
      box-shadow: 0 16px 34px -14px rgba(24, 24, 27, .56);
    }}
    .hint {{
      margin-top: 8px;
      margin-bottom: 0;
      font-size: 12px;
    }}
    .compact-help {{
      display: inline;
      margin-left: 6px;
      color: var(--muted);
      font-weight: 500;
      font-size: 12px;
    }}
    .topline {{
      display: none;
    }}
    .badge {{
      min-height: 26px;
      display: inline-flex;
      align-items: center;
      padding: 0 10px;
      border: 1px solid var(--line);
      border-radius: 999px;
      background: rgba(255, 255, 255, .76);
      color: #52525b;
      font-size: 12px;
      font-weight: 650;
      white-space: nowrap;
    }}
    @media (max-width: 640px) {{
      body {{ padding: 10px; }}
      main {{ padding: 10px; }}
      .setup-header {{ align-items: flex-start; padding: 6px 4px 10px; }}
      .title-wrap {{ align-items: flex-start; }}
      .panel-grid, .panel-wide {{ grid-template-columns: 1fr; }}
      .grid, .checks {{ grid-template-columns: 1fr; }}
      .span-2 {{ grid-column: auto; }}
      .row {{ grid-template-columns: 1fr; }}
      .badge {{ display: none; }}
    }}
{SETUP_SELECT_CSS}  </style>
</head>
<body>
  <main>
    <div class="setup-header">
      <div class="title-wrap">
        <div class="brand-mark">FCB</div>
        <div>
          <h1>初始化 FileCodeBox</h1>
          <p>首次配置管理员密码、上传限制和取件策略，后续可在后台调整。</p>
        </div>
      </div>
      <span class="badge">首次配置向导</span>
    </div>
    <form method="post" action="{setup_action}" autocomplete="off">
      {error_block}
      <div class="panel-grid">
        <section class="panel">
          <div class="panel-title">基础设置</div>
          <label for="site_name">站点名称</label>
          <input id="site_name" name="site_name" maxlength="80" value="{escaped_site_name}" placeholder="文件快递柜 - FileCodeBox">

          <label for="admin_password">管理员密码</label>
          <input id="admin_password" name="admin_password" type="password" minlength="8" required autofocus>

          <label for="confirm_password">确认管理员密码</label>
          <input id="confirm_password" name="confirm_password" type="password" minlength="8" required>
        </section>

        <section class="panel">
          <div class="panel-title">上传设置</div>
          <label for="upload_size_value">单文件大小限制</label>
          <div class="row">
            <input id="upload_size_value" name="upload_size_value" type="number" min="1" value="{upload_size_value}" required>
            <select name="upload_size_unit" aria-label="文件大小单位">
              {size_unit_options}
            </select>
          </div>

          <label for="upload_count">上传频率 <span class="compact-help">次数 / 分钟</span></label>
          <div class="row">
            <input id="upload_count" name="upload_count" type="number" min="1" value="{upload_count}" required>
            <input name="upload_minute" type="number" min="1" value="{upload_minute}" aria-label="上传检测窗口分钟" required>
          </div>

          <div class="grid">
            <input type="hidden" name="open_upload" value="0">
            <label class="check"><input type="checkbox" name="open_upload" value="1"{open_upload_checked}> 允许游客上传</label>
            <input type="hidden" name="enable_chunk" value="0">
            <label class="check"><input type="checkbox" name="enable_chunk" value="1"{chunk_checked}> 启用切片上传</label>
          </div>
        </section>

        <section class="panel">
          <div class="panel-title">取件与保存</div>
          <label for="error_count">取件错误频率 <span class="compact-help">次数 / 分钟</span></label>
          <div class="row">
            <input id="error_count" name="error_count" type="number" min="1" value="{error_count}" required>
            <input name="error_minute" type="number" min="1" value="{error_minute}" aria-label="取件错误检测窗口分钟" required>
          </div>

          <label for="login_count">管理员登录失败频率 <span class="compact-help">次数 / 分钟</span></label>
          <div class="row">
            <input id="login_count" name="login_count" type="number" min="1" value="{login_count}" required>
            <input name="login_minute" type="number" min="1" value="{login_minute}" aria-label="登录失败检测窗口分钟" required>
          </div>

          <label for="save_time_value">最长保存时间 <span class="compact-help">单位选“永久”时表示不限制</span></label>
          <div class="row">
            <input id="save_time_value" name="save_time_value" type="number" min="0" value="{save_time_value}" required>
            <select name="save_time_unit" aria-label="最长保存时间单位">
              {save_time_unit_options}
            </select>
          </div>

          <label for="code_generate_type">提取码类型</label>
          <select id="code_generate_type" name="code_generate_type">
            {code_type_options}
          </select>
        </section>

        <section class="panel panel-wide">
          <div>
            <div class="panel-title">可用策略</div>
          <label>允许的过期方式</label>
          <div class="checks">
            {expire_style_inputs}
          </div>
          </div>

          <div>
          <label for="allowed_file_types">允许文件类型 <span class="compact-help">逗号分隔，* 表示不限制</span></label>
          <input id="allowed_file_types" name="allowed_file_types" value="{escaped_allowed_types}" placeholder="* 或 .zip, image/*">
          </div>
        </section>
      </div>
      <button type="submit">完成初始化</button>
    </form>
  </main>
  <script>{SETUP_SELECT_JS}</script>
</body>
</html>"""


def build_setup_success_page() -> str:
    admin_url = prefixed_path("/#/admin")
    return """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="2;url=__ADMIN_URL__">
  <title>初始化完成</title>
  <style>
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 24px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f6f8fb;
      color: #172033;
    }
    main {
      width: min(100%, 420px);
      padding: 28px;
      border: 1px solid #d9e1ec;
      border-radius: 8px;
      background: #fff;
      text-align: center;
      box-shadow: 0 18px 50px rgba(23, 32, 51, .08);
    }
    h1 { margin: 0 0 10px; font-size: 24px; letter-spacing: 0; }
    p { margin: 0 0 22px; color: #60708a; line-height: 1.65; }
    a {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 42px;
      padding: 0 18px;
      border-radius: 6px;
      background: #2563eb;
      color: white;
      text-decoration: none;
      font-weight: 700;
    }
  </style>
</head>
<body>
  <main>
    <h1>初始化完成</h1>
    <p>管理员密码已设置，请使用刚才的密码登录后台。</p>
    <a href="__ADMIN_URL__">进入后台</a>
  </main>
</body>
</html>""".replace("__ADMIN_URL__", admin_url)

def setup_response(content: str, status_code: int = 200) -> HTMLResponse:
    return HTMLResponse(
        content=content,
        status_code=status_code,
        media_type="text/html",
        headers={"Cache-Control": "no-store"},
    )


def is_setup_path(path: str) -> bool:
    return path.rstrip("/") == "/setup"


def wants_html_response(request: Request) -> bool:
    if request.method not in {"GET", "HEAD"}:
        return False
    accept = request.headers.get("accept", "")
    return not accept or "text/html" in accept or "*/*" in accept


async def read_setup_payload(request: Request) -> dict:
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
        return data if isinstance(data, dict) else {}

    body = (await request.body()).decode("utf-8")
    return {
        key: values if len(values) > 1 else values[-1]
        for key, values in parse_qs(body).items()
    }
