(() => {
  const capture = () => {
  const visible = node => Boolean(node.getClientRects().length) &&
    getComputedStyle(node).visibility === 'visible';
  const selector = 'h1, [role="heading"][aria-level="1"]';
  const path = location.pathname;
  const verify = /^\/verify(?:\/|$)/.test(path);
  const login = /^\/buyer\/login(?:\/|$)/.test(path);
  if (verify || login) {
    const text = document.body?.innerText ?? '';
    const access = verify
      ? (/login necessário|faça login para continuar/i.test(text) ? 'verify-login' : 'verify')
      : 'login';
    return {access};
  }
  const boundary = /^(?:cupons? de loja|cartão de crédito|opções de parcelamento|enviado de|frete|variações?|tamanho|quantidade|descrição do produto|produtos relacionados|você também pode gostar)(?:\s|$|:)/i;
  const tidy = value => value.normalize("NFKC").replace(/\p{Cf}/gu, "")
    .replace(/[‐‑‒–—−]/g, "-").replace(/R\s*\$\s*/gi, "R$")
    .replace(/(\d)\s*,\s*(\d{2})(?!\d)/g, "$1,$2").replace(/\s+/g, " ").trim();
  const amount = String.raw`\d+(?:\.\d{3})*,\d{2}`;
  const price = String.raw`R\$${amount}(?:\s*(?:-|~|a|até)\s*(?:R\$)?${amount})?`;
  const priceRow = new RegExp(
    String.raw`^(?:por\s+)?(?:a partir de\s+)?(${price})(?:\s+(?:com cupom|no pix)(?:\s*[›>❯»]?\s*(?:ou\s+|sem cupom\s*:?\s*)R\$${amount})?\s*[›>❯»]?)?$`, "i");
  const semanticPrice = '[itemprop="price"], [data-testid="product-price"], [data-testid="item-price"]';
  const struckStyle = node => {
    for (let element = node; element && element !== document.body; element = element.parentElement) {
      if (element.matches("s, del, strike") ||
          getComputedStyle(element).textDecorationLine.includes("line-through")) return true;
    }
    return false;
  };

  function otherPriceContext(node, heading) {
    for (let level = 0; node && level < 4 && !node.contains(heading); level++, node = node.parentElement) {
      const text = tidy(node.innerText || "");
      if (text.length > 150 || node.getBoundingClientRect().height > 105) break;
      if (/^\s*(?:\d+\s*[x×](?:\s|de\b|R\$)|(?:frete|envio|parcelas?|parcelamento|cartão de crédito|cupom de|desconto de|economize)\b)/i.test(text) ||
          /R\$[\d.,]+\s*(?:\/|por)\s*parcela\b/i.test(text)) return true;
    }
    return false;
  }

  function productIdentity(value) {
    try {
      const url = new URL(value, location.href);
      if (url.protocol !== "https:" || !/^(?:www\.|m\.)?shopee\.com\.br$/.test(url.hostname)) return "";
      const match = url.pathname.match(/^\/(?:universal-link\/)?(?:product|opaanlp)\/(\d+)\/(\d+)\/?$/) ||
        url.pathname.match(/-i\.(\d+)\.(\d+)\/?$/);
      return match ? match.slice(1).join("/") : "";
    } catch {
      return "";
    }
  }

  function structuredSale(previous) {
    const id = productIdentity(location.href);
    const params = new URL(location.href).searchParams;
    const selectedVariation = ["model_id", "modelId", "rModelId", "vModelId"].some(key => params.has(key));
    if (!id || !previous.length || selectedVariation) return null;
    const sale = new Set();
    const numeric = value => {
      const text = String(value ?? "").trim().replace(",", ".");
      if (!/^\d+(?:\.\d{1,2})?$/.test(text)) return 0;
      return Number(text);
    };
    for (const script of document.querySelectorAll('script[type="application/ld+json"]')) {
      const raw = script.textContent;
      if (!raw || raw.length > 200000) continue;
      try {
        const parsed = JSON.parse(raw);
        const entries = Array.isArray(parsed) ? parsed : [parsed, ...(parsed?.["@graph"] || [])];
        for (const entry of entries) {
          if (![entry?.["@type"]].flat().includes("Product") ||
              ![entry.url, entry["@id"], entry.mainEntityOfPage?.["@id"]]
                .some(url => typeof url === "string" && productIdentity(url) === id)) continue;
          for (const offer of [entry.offers].flat()) {
            if (offer?.["@type"] !== "Offer" || offer.priceCurrency !== "BRL" ||
                (offer.url && productIdentity(offer.url) !== id) ||
                !/\/(?:InStock|LimitedAvailability)$/.test(offer.availability || "")) continue;
            const value = numeric(offer.price);
            if (value > 0 && previous.some(item => {
              const old = item.match(/^R\$([\d.]+,\d{2})$/)?.[1];
              return old && numeric(old.replace(/\./g, "")) > value;
            })) sale.add(value);
          }
        }
      } catch {
        // Ignore invalid or unrelated structured snippets.
      }
    }
    if (sale.size !== 1) return null;
    return "R$" + sale.values().next().value.toFixed(2).replace(".", ",");
  }

  function visualPrice(heading) {
    const title = heading.getBoundingClientRect();
    if (!title.width || !title.height) return null;
    // Inline badges can put the heading's text to the right of its price column.
    let columnLeft = Math.max(0, title.left - 100);
    for (let parent = heading.parentElement, depth = 0;
         parent && parent !== document.body && depth < 3; parent = parent.parentElement, depth++) {
      const rect = parent.getBoundingClientRect();
      if (rect.width && rect.left <= title.left && title.left - rect.left <= 160 &&
          rect.right <= title.right + 100) columnLeft = Math.min(columnLeft, rect.left);
    }
    let bottom = title.bottom + 260;
    const nodes = new Set();
    const nearby = [];
    const fragments = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const leaf = walker.currentNode;
      const parent = leaf.parentElement;
      const fragment = tidy(leaf.textContent);
      if (!parent || (!/R\$|^[\d,. -]+$|^(?:com cupom|no pix|a partir de)\b|^(?:a|até|~)$/i.test(fragment) &&
          !boundary.test(fragment)) || !visible(parent)) continue;
      const range = document.createRange();
      range.selectNodeContents(leaf);
      const box = range.getBoundingClientRect();
      if (!box.width || box.top < title.bottom - 4 || box.top >= bottom ||
          box.left < columnLeft || box.left >= title.right) continue;
      if (boundary.test(fragment)) {
        bottom = Math.min(bottom, box.top);
        continue;
      }
      fragments.push({node: parent, text: fragment, top: box.top, left: box.left});
      if (nearby.length < 18 && /R\$/.test(fragment)) nearby.push({text: fragment, top: box.top, left: box.left, node: parent});
      for (let node = parent, level = 0; node && level < 4; node = node.parentElement, level++) {
        if (node.contains(heading)) break;
        nodes.add(node);
      }
    }
    const amounts = [];
    for (const node of nodes) {
      const box = node.getBoundingClientRect();
      if (!visible(node) || box.top < title.bottom - 5 || box.top >= bottom ||
          box.left < columnLeft || box.left >= title.right || box.height > 95) continue;
      const marked = Boolean(node.closest(semanticPrice));
      const struck = struckStyle(node);
      let value = tidy(node.innerText || "");
      const containsPrevious = !struck && [...node.querySelectorAll("s, del, strike, span, div")].some(child =>
        /R\$/.test(tidy(child.innerText || "")) && struckStyle(child));
      if (containsPrevious || !priceRow.test(value)) {
        const parts = fragments.filter(item => item.top < bottom && node.contains(item.node) &&
          struckStyle(item.node) === struck && !otherPriceContext(item.node, heading));
        if (parts.length && parts.every(item => Math.abs(item.top - parts[0].top) <= 22)) {
          value = tidy(parts.map(item => item.text).join(" "));
        }
      }
      const match = value.match(priceRow);
      if (!match || (containsPrevious && value === tidy(node.innerText || ""))) continue;
      if (!struck && otherPriceContext(node, heading)) continue;
      const fontSize = Math.max(parseFloat(getComputedStyle(node).fontSize),
        ...[...node.querySelectorAll("span, strong, b")].slice(0, 16)
          .map(child => parseFloat(getComputedStyle(child).fontSize)));
      if (!struck && !marked && fontSize < 19) continue;
      amounts.push({node, value, price: match[1], top: box.top, left: box.left,
        fontSize, marked, struck});
    }
    const live = amounts.filter(item => !item.struck);
    live.sort((a, b) => Number(b.marked) - Number(a.marked) ||
      (Math.abs(a.top - b.top) > 19 ? a.top - b.top :
        b.fontSize - a.fontSize || a.left - b.left || b.value.length - a.value.length));
    const visibleNearby = nearby.filter(item => item.top < bottom);
    const previousRows = amounts.filter(item => item.struck);
    const previousPrices = [...new Set(previousRows.map(item => item.price))];
    const previous = previousRows.sort((a, b) => a.top - b.top)[0];
    const x = columnLeft;
    const y = Math.max(title.bottom + 1, previous ? previous.top - 18 : title.bottom + 10);
    const stopX = previous && previous.left - x >= 105
      ? previous.left - 3 : Math.min(title.right + 12, x + 390);
    const stopY = Math.min(bottom, previous ? previous.top + 33 : y + 155);
    const region = {x, y, width: stopX - x, height: stopY - y,
      wideWidth: Math.min(title.right + 12, x + 420) - x,
      viewportWidth: innerWidth, viewportHeight: innerHeight,
      title: heading.innerText.trim(), struck: previousPrices};
    const diagnostic = visibleNearby.map(item => item.text + (struckStyle(item.node) ? " (riscado)" : "")).join(" / ");
    let row = live[0];
    if (row) {
      // Prefer the enclosing label for the same amount if the price is split across elements.
      const first = row;
      const related = live.filter(entry => (entry.node.contains(first.node) || first.node.contains(entry.node)) &&
        entry.price.startsWith(first.price) &&
        Math.abs(entry.top - first.top) < 20);
      row = [first, ...related].sort((a, b) => b.value.length - a.value.length)[0];
    } else {
      // Compact layouts can render the only current price as an ordinary text node.
      const compact = new Map();
      for (const item of visibleNearby) {
        const match = item.text.match(priceRow);
        if (!match || item.top > title.bottom + 185 || item.left > columnLeft + 320 ||
            struckStyle(item.node) || otherPriceContext(item.node, heading)) continue;
        compact.set(match[1], {price: match[1], value: item.text, top: item.top});
      }
      if (compact.size > 1) return {diagnostic, region};
      row = compact.values().next().value;
      if (!row) {
        const value = structuredSale(previousPrices);
        if (!value) return {diagnostic, region};
        return {diagnostic, visual: {title: heading.innerText.trim(),
          block: [value, ...previousPrices].join("\n"), firstPriceBlock: value,
          trustedCurrent: true, struck: previousPrices}};
      }
    }
    const struck = amounts.filter(item => item.struck && Math.abs(item.top - row.top) < 25)
      .map(item => item.value);
    return {diagnostic, visual: {title: heading.innerText.trim(), block: [row.value, ...struck].join("\n"),
      firstPriceBlock: row.price, trustedCurrent: true, struck}};
  }
  const headings = [...document.querySelectorAll(selector)].filter(heading =>
    visible(heading) && heading.innerText.trim());
  const h1 = headings.filter(heading => heading.tagName === "H1");
  const title = h1.length === 1 ? h1[0] : headings.length === 1 ? headings[0] : null;
  return {access: "", ...(title ? visualPrice(title) : null)};
};
  function productPhoto() {
    // The social metadata is the first choice, including for listings with a video.
    for (const property of ["og:image:secure_url", "og:image", "og:image:url"]) {
      const value = document.querySelector(`meta[property="${property}"]`)?.content;
      if (isProductCdn(value)) return value;
    }
    const heading = document.querySelector('h1, [role="heading"][aria-level="1"]');
    if (!heading) return "";
    const title = heading.getBoundingClientRect();
    const photos = [...document.images].flatMap(image => {
      const source = image.currentSrc || image.src;
      const box = image.getBoundingClientRect();
      const besideTitle = box.right <= title.left + 24 && box.top < title.bottom + 160 &&
        box.bottom > title.top;
      return besideTitle && box.width >= 220 && box.height >= 220 && isProductCdn(source)
        ? [{source, area: box.width * box.height}] : [];
    });
    photos.sort((a, b) => b.area - a.area);
    return photos[0]?.source || "";
  }

  function isProductCdn(source) {
    if (!source) return false;
    try {
      const {protocol, hostname, pathname} = new URL(source, location.href);
      return protocol === "https:" &&
        (hostname === "cf.shopee.com.br" || hostname.endsWith(".img.susercontent.com")) &&
        /^\/file\/[^/]+/.test(pathname);
    } catch {
      return false;
    }
  }

  const canonical = document.querySelector('link[rel="canonical"]')?.href ||
    document.querySelector('meta[property="og:url"]')?.content || "";
  return {url: location.href, canonical, photo: productPhoto(), ...capture()};
})();
