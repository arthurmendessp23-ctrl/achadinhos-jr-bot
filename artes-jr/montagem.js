"use strict";

function renderArt(canvas, template, photo, offer) {
  const ctx = canvas.getContext("2d");
  const story = canvas.height === 1920;
  const W = canvas.width;
  const layout = story ? {
    header: 570, photoBottom: 1375, priceBottom: 1538, bottom: 1920,
    photoTop: 661,
  } : {
    header: 365, photoBottom: 938, priceBottom: 1099, bottom: 1350,
    photoTop: 428,
  };
  const slices = [[0, 500, 0, layout.header], [500, 1200, layout.header, layout.photoBottom],
    [1355, 1672, layout.priceBottom, layout.bottom]];
  for (const [start, end, top, bottom] of slices) {
    const y = (template.naturalHeight ?? template.height) / 1672;
    ctx.drawImage(template, 0, start * y, template.naturalWidth ?? template.width, (end - start) * y,
      0, top, W, bottom - top);
  }

  // Keep the complete product visible and preserve its proportions.
  const frame = {x: 70, y: layout.photoTop, w: 920, h: layout.photoBottom - layout.photoTop - 18};
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(frame.x, frame.y, frame.w, frame.h, 28);
  ctx.clip();
  const scale = Math.min((frame.w - 48) / photo.width, (frame.h - 36) / photo.height);
  const width = photo.width * scale;
  const height = photo.height * scale;
  ctx.drawImage(photo, frame.x + (frame.w - width) / 2, frame.y + (frame.h - height) / 2, width, height);
  ctx.restore();

  ctx.fillStyle = "#fff2dd";
  ctx.fillRect(0, layout.photoBottom, W, layout.priceBottom - layout.photoBottom);
  const current = (offer.starting ? "A partir de " : "") + money(offer.current);
  const condition = offer.condition || "";
  const was = offer.old ? "De " + money(offer.old) : "";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  if (was) {
    ctx.fillStyle = "#854154";
    ctx.font = "600 30px system-ui, sans-serif";
    const y = layout.photoBottom + 32;
    ctx.fillText(was, W / 2, y);
    const half = ctx.measureText(was).width / 2;
    ctx.fillRect(W / 2 - half, y - 1, half * 2, 2);
  }
  ctx.fillStyle = "#9d0034";
  ctx.font = "900 68px system-ui, sans-serif";
  ctx.fillText(current, W / 2, layout.photoBottom + (was ? 83 : 69), W - 100);
  if (condition) {
    ctx.font = "700 31px system-ui, sans-serif";
    ctx.fillText(condition, W / 2, layout.photoBottom + 135);
  }
}

function png(canvas) {
  return new Promise((resolve, reject) => canvas.toBlob(
    blob => blob ? resolve(blob) : reject(new Error("Não consegui salvar a arte em PNG.")), "image/png"));
}
