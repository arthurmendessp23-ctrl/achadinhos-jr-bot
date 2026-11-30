"use strict";

async function productPhoto(value) {
  let url;
  try {
    url = new URL(value.startsWith("//") ? "https:" + value : value);
  } catch {
    throw new Error("A Shopee não disponibilizou a foto principal deste produto.");
  }
  if (url.protocol !== "https:" || url.port || url.username || url.password ||
      !(url.hostname === "cf.shopee.com.br" || url.hostname.endsWith(".img.susercontent.com"))) {
    throw new Error("A foto principal não está em um endereço de imagem da Shopee reconhecido.");
  }
  try {
    const response = await fetch(url, {credentials: "omit", redirect: "error", signal: AbortSignal.timeout(12000)});
    const type = response.headers.get("Content-Type") || "";
    if (!response.ok || !/^image\/(?:jpeg|png|webp|avif|gif)(?:;|$)/i.test(type)) throw new Error();
    const blob = await response.blob();
    if (blob.size > 12 * 1024 * 1024) throw new Error();
    return await createImageBitmap(blob);
  } catch {
    throw new Error("Não consegui baixar a foto do anúncio. Tente gerar novamente.");
  }
}
