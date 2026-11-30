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
  const boundary = /^(?:cupons? de loja|cartão de crédito|opções de parcelamento|enviado de|frete|tamanho|quantidade)\b/i;
  const currency = /R[\s\p{Cf}]*\$[\s\p{Cf}]*\d/u;
  const tidy = value => value.normalize("NFKC").replace(/\p{Cf}/gu, "").replace(/\s+/g, " ").trim();
  function visualPrice(heading) {
    const titleRect = heading.getBoundingClientRect();
    if (!titleRect.width || !titleRect.height) return null;
    let bottom = titleRect.bottom + 240;
    const candidates = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const leaf = walker.currentNode;
      const parent = leaf.parentElement;
      const fragment = tidy(leaf.textContent);
      if (!parent || (!currency.test(fragment) && !/^R\s*\$$/.test(fragment) &&
          !boundary.test(fragment)) || !visible(parent)) continue;
      const range = document.createRange();
      range.selectNodeContents(leaf);
      const box = range.getBoundingClientRect();
      if (!box.width || box.top < titleRect.bottom - 3 || box.top >= bottom ||
          box.left < titleRect.left - 12 || box.left >= titleRect.right) continue;
      if (boundary.test(fragment)) {
        bottom = Math.min(bottom, box.top);
        continue;
      }
      const style = getComputedStyle(parent);
      const struck = style.textDecorationLine.includes("line-through") ||
        Boolean(parent.closest("s, del, strike")) ||
        Boolean(parent.parentElement && getComputedStyle(parent.parentElement).textDecorationLine.includes("line-through"));
      if (!struck && parseFloat(style.fontSize) < 22) continue;
      const value = tidy(parent.innerText);
      if (!/^R\s*\$\s*\d/.test(value) || value.length > 140) continue;
      candidates.push({value, top: box.top, left: box.left, struck});
    }
    const amounts = candidates.filter(item => item.top < bottom)
      .sort((a, b) => Math.abs(a.top - b.top) < 4 ? a.left - b.left : a.top - b.top);
    const first = amounts.find(item => !item.struck);
    if (!first) return null;
    const struck = amounts.filter(item => item.struck && Math.abs(item.top - first.top) < 20)
      .map(item => item.value);
    return {title: heading.innerText.trim(), block: [first.value, ...struck].join("\n"),
      firstPriceBlock: first.value, struck};
  }
  for (const heading of document.querySelectorAll(selector)) {
    if (!visible(heading) || !heading.innerText.trim()) continue;
    for (let section = heading.parentElement; section && section !== document.body;
         section = section.parentElement) {
      // O DOM pode colocar o título e o preço em nós independentes.
      // O Range define a região sem comparar duas versões renderizadas do título.
      const afterTitle = document.createRange();
      afterTitle.setStartAfter(heading);
      afterTitle.setEnd(section, section.childNodes.length);
      const block = afterTitle.cloneContents();
      const text = section.innerText;
      const titleAt = text.indexOf(heading.innerText);
      const rendered = titleAt < 0 ? "" : text.slice(titleAt + heading.innerText.length);
      const sectionPrices = [];
      const pattern = /^\s*R\s*\$\s*\d[\d.]*\s*,\s*\d{2}(?:\s*[-‐‑‒–—−]\s*(?:R\s*\$\s*)?\d[\d.]*\s*,\s*\d{2})?\s*$/;
      for (const node of section.querySelectorAll("span, div, p")) {
        if (node.contains(heading) || !visible(node) ||
            !(heading.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) ||
            parseFloat(getComputedStyle(node).fontSize) < 22 ||
            getComputedStyle(node).textDecorationLine.includes("line-through")) continue;
        const before = document.createRange();
        before.setStartAfter(heading);
        before.setEndBefore(node);
        if (/cartão\s+de\s+crédito|parcelamento|enviado\s+de|\bfrete\b|tamanho\b/i.test(before.toString())) continue;
        const value = node.innerText?.normalize("NFKC").trim()
          .replace(/[\u00ad\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]/g, "");
        if (value && pattern.test(value)) sectionPrices.push(value);
      }
      const raw = block.textContent?.trim() ?? "";
      const hasPrice = /R[\s\p{Cf}]*\$[\s\p{Cf}]*\d/u.test(rendered || raw);
      if (!hasPrice && !sectionPrices.length) continue;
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
      const candidate = {
        title: heading.innerText.trim(),
        block: (rendered || raw).slice(0, 1500),
        firstPriceBlock: sectionPrices[0] || "",
        struck,
      };
      candidates.push(candidate);
      if (/\n\s*(?:cup(?:om|ons)\s+de\s+loja|cartão\s+de\s+crédito|enviado\s+de|frete\b|tamanho\b)/i.test(rendered))
        break;
    }
  }
  // A caixa de preço também pode estar em outro contêiner, próximo do título na tela.
  const headings = [...document.querySelectorAll(selector)].filter(heading =>
    visible(heading) && heading.innerText.trim());
  const title = headings.length === 1 ? headings[0] : null;
  return {access: "", candidates, visual: title ? visualPrice(title) : null};
};
  return { url: location.href, ...capture() };
})();
