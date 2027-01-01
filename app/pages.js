// GitHub Pages serves this data alongside the application at any project path.
// Verify the uncompressed JSON so gzip metadata can vary between build hosts.
async function publishedData(file = 'atlas', checksum = 'b4fee4ea871de574a333a691748dcfc8972250b6b5979ac3768163538d633426') {
  const source = new URL('./data/' + file + '.bin?v=' + checksum.slice(0, 16), document.baseURI).href;

  async function extract(bytes) {
    if (new Uint8Array(bytes)[0] === 0x1f) {
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      bytes = await new Response(stream).arrayBuffer();
    }
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const hex = Array.from(digest, (b) => b.toString(16).padStart(2, '0')).join('');
    if (hex !== checksum) throw new Error('The atlas data checksum did not match.');
    return new TextDecoder().decode(bytes);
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
      '<p><a href="https://github.com/achrysaetos/city-attractions-v3/releases">See available offline editions</a></p></div>';
    opening.querySelector('button').onclick = () => location.reload();
  }
}
