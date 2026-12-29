// The public copy at the release commit is byte-identical to the downloadable map.
// GitHub's raw endpoint permits browser reads. Only the verified JSON is used.
async function publishedData() {
  const source =
    'https://raw.githubusercontent.com/achrysaetos/city-attractions-v3/452d1fa5887a7f7637f1854613d806db9d568cf3/outputs/balanced-atlas/City-Atlas.html';
  const checksum = '5f4a92c2f96cbf97c7922a21b6f1a0036b0c002743f927cbc2bce1b83695f92b';

  async function extract(bytes) {
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const hex = Array.from(digest, (b) => b.toString(16).padStart(2, '0')).join('');
    if (hex !== checksum) throw new Error('The atlas data checksum did not match.');
    const text = new TextDecoder().decode(bytes);
    const marker = '<script id="data" type="application/json">';
    const start = text.indexOf(marker);
    const end = text.indexOf('</scr' + 'ipt>', start + marker.length);
    if (start < 0 || end < 0) throw new Error('The atlas data block is missing.');
    return text.slice(start + marker.length, end);
  }

  let cache;
  try {
    cache = await caches.open('city-attractions-v3-map');
    const cached = await cache.match(source);
    if (cached) return await extract(await cached.arrayBuffer());
  } catch {
    // A fresh copy also works when storage is unavailable or the saved copy is damaged.
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch(source, {
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      signal: controller.signal,
    });
    if (!response.ok) throw new Error('Map download failed with HTTP ' + response.status);
    const bytes = await response.arrayBuffer();
    const json = await extract(bytes);
    if (cache) cache.put(source, new Response(bytes)).catch(() => {});
    return json;
  } finally {
    clearTimeout(timeout);
  }
}

async function openPublishedAtlas(start) {
  const atlas = document.getElementById('atlas');
  const opening = document.getElementById('opening');
  atlas.inert = true;
  try {
    document.getElementById('data').textContent = await publishedData();
    start();
    atlas.inert = false;
  } catch (error) {
    console.error(error);
    opening.removeAttribute('aria-label');
    opening.setAttribute('role', 'alert');
    opening.innerHTML =
      '<div class="blank"><h3>The map couldn’t load</h3>' +
      '<p>Check your connection and try again.</p>' +
      '<button type="button" class="primary">Try again</button>' +
      '<p><a href="https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas.html">Download the offline edition</a></p></div>';
    opening.querySelector('button').onclick = () => location.reload();
  }
}
