/* 补齐 MkDocs 内置主题 zh_CN 语言包未覆盖的硬编码英文属性，README 零改动。 */
(function () {
  function localizeShell() {
    const nav = document.querySelector('[aria-label="Toggle navigation"]');
    if (nav) nav.setAttribute('aria-label', '切换导航');
    for (const a of document.querySelectorAll('a.headerlink[title="Permanent link"]')) {
      a.setAttribute('title', '固定链接');
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', localizeShell);
  } else {
    localizeShell();
  }
})();
