(() => {
  const capture = () => {
  const visible = node => Boolean(node.getClientRects().length) &&
    getComputedStyle(node).visibility === 'visible';
  const selector = 'h1, [role="heading"][aria-level="1"]';
  const candidates = [];
  const path = location.pathname;
  const verify = /^\/verify(?:\/|$)/.test(path);
  const login = /^\/buyer\/login(?:\/|$)/.test(path);
  if (verify || login) {
    const text = document.body?.innerText ?? '';
    const access = verify
      ? (/login necessário|faça login para continuar/i.test(text) ? 'verify-login' : 'verify')
      : 'login';
    return {access, candidates};
  }
  for (const heading of document.querySelectorAll(selector)) {
    if (!visible(heading) || !heading.innerText.trim()) continue;
    for (let section = heading.parentElement; section && section !== document.body;
         section = section.parentElement) {
      const text = section.innerText;
      const titleAt = text.indexOf(heading.innerText);
      if (titleAt < 0) continue;
      const block = text.slice(titleAt + heading.innerText.length);
      if (!/R\s*\$\s*\d/.test(block)) continue;
      const struck = [...section.querySelectorAll('del, s, strike, [class], [style]')]
        .filter(node => visible(node) && !node.contains(heading) &&
          (heading.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) &&
          /line-through/.test(getComputedStyle(node).textDecorationLine) &&
          /^\s*R\s*\$\s*[\d.,\s]+\s*$/.test(node.innerText ?? ''))
        .filter(node => {
          const before = document.createRange();
          before.setStartAfter(heading);
          before.setEndBefore(node);
          return before.toString().length < 1500;
        })
        .map(node => node.innerText.trim());
      candidates.push({title: heading.innerText.trim(), block: block.slice(0, 1500), struck});
      if (/\n\s*(?:cup(?:om|ons)\s+de\s+loja|cartão\s+de\s+crédito|enviado\s+de|frete\b|tamanho\b)/i.test(block))
        break;
    }
  }
  return {access: "", candidates};
};
  return { url: location.href, ...capture() };
})();
