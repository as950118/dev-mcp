"""OAuth 로그인 성공 후 브라우저 응답."""
from __future__ import annotations

import json
from urllib.parse import urlparse

from starlette.responses import HTMLResponse, RedirectResponse, Response


def oauth_login_success_response(redirect_url: str) -> Response:
    """로그인 성공 후 Cursor OAuth callback 으로 넘김.

    - http(s):// (loopback 포함): OAuth 표준 302 redirect
    - cursor:// 등 custom scheme: callback 트리거 + 탭 수동 닫기 안내

    참고: Cursor 가 OS 기본 브라우저를 열어도 window.close() 는 동작하지 않음.
    브라우저는 script 가 연 창만 닫을 수 있음 (W3C 보안 정책).
    """
    target = str(redirect_url)
    scheme = (urlparse(target).scheme or "").lower()

    if scheme in ("http", "https"):
        return RedirectResponse(url=target, status_code=302)

    target_js = json.dumps(target)
    body = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8"/>
  <title>SATC MCP — 연결 완료</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 440px; margin: 72px auto; text-align: center; line-height: 1.65; color: #222; }}
    .ok {{ color: #0a7; font-size: 2rem; margin-bottom: 0.5rem; }}
    .hint {{ margin-top: 1.25rem; padding: 12px 16px; background: #f5f7fa; border-radius: 8px; font-size: 0.95rem; }}
    kbd {{ background: #e8ecf0; border-radius: 4px; padding: 2px 6px; font-size: 0.9em; }}
  </style>
</head>
<body>
  <div class="ok">✓</div>
  <h2>Cursor 연결 완료</h2>
  <p>Cursor로 돌아가 MCP 인증을 마쳤습니다.</p>
  <p class="hint">
    이 탭은 <strong>자동으로 닫히지 않습니다</strong>.<br/>
    (Cursor 가 연 브라우저도 브라우저 보안상 script 로 닫을 수 없습니다.)<br/>
    <kbd>⌘</kbd>+<kbd>W</kbd> (Mac) 또는 <kbd>Ctrl</kbd>+<kbd>W</kbd> (Windows)로 닫아 주세요.
  </p>
  <script>
    (function () {{
      var target = {target_js};
      try {{ window.location.replace(target); }} catch (e) {{}}
    }})();
  </script>
</body>
</html>"""
    return HTMLResponse(body, status_code=200)
