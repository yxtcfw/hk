/* 站点壳层增强：给渲染后的每个 <pre> 注入一键复制按钮，Markdown 真源零改动。 */
(function () {
  function attachCopyButtons() {
    for (const pre of document.querySelectorAll('pre')) {
      if (pre.dataset.copyReady) continue;
      pre.dataset.copyReady = '1';
      const bar = document.createElement('div');
      bar.className = 'code-copy-bar';
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'code-copy';
      btn.textContent = '复制';
      btn.title = '点击复制代码';
      btn.setAttribute('aria-label', '复制代码块');
      bar.appendChild(btn);
      pre.parentNode.insertBefore(bar, pre);

      btn.addEventListener('click', async () => {
        const text = (pre.querySelector('code') || pre).textContent.replace(/\n$/, '');
        let ok = false;
        try {
          if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
            ok = true;
          } else {
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            ok = document.execCommand('copy');
            ta.remove();
          }
        } catch (_) {
          ok = false;
        }
        btn.textContent = ok ? '已复制' : '复制失败';
        setTimeout(() => { btn.textContent = '复制'; }, 1800);
      });
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', attachCopyButtons);
  } else {
    attachCopyButtons();
  }
})();
