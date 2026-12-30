// Small original city sketches. Draw in one coordinate system so the skyline
// can also be used as a compact city-picker thumbnail.
const landmarks = {
  pa: `<path fill-rule="evenodd" d="M77 84Q103 60 107 14h6q4 46 30 70h-12a22 20 0 0 0-42 0Zm20-23q9-14 13-35 4 21 13 35Z"/>
    <path d="M109 3h2v11h-2zM105 12h10v4h-10zM98 45h24v3H98zM89 60h42v5H89z"/>
    <path d="M98 46h24M89 62h42m-32-12 3 5-8 4m27-9-3 5 8 4M96 66l-8 8 4 2m32-10 8 8-4 2" stroke="white" opacity=".76" fill="none"/>
    <path fill-rule="evenodd" d="M35 84V55h35v29H59V72a6.5 7 0 0 0-13 0v12ZM34 51h37v3H34Z"/>
    <path d="M35 59h35m-30 6v14m25-14v14" stroke="white" opacity=".6" stroke-width="1.8"/>
    <path d="M143 84V54h-1q0-7 5-10 5 3 5 10h-1v30Zm13 0V49h-2q0-16 10-19 10 3 10 19h-2v35Zm21 0V56h-2q0-8 5-10 5 2 5 10h-1v28Z"/>
    <path d="M164 32V24m-3 3h6m-20 13v9m33-7v9" stroke="currentColor" stroke-width="1.7"/>
    <path d="M154 49h20m-22 20 12-10 12 10m-18 9v-6m6 6v-6m6 6v-6" stroke="white" opacity=".7" fill="none" stroke-width="1.6"/>`,
  rm: `<path d="M131 84V49h5c0-16 9-24 16-27v-5q3-5 6 0v5c7 3 16 11 16 27h5v35Z" opacity=".84"/>
    <path d="M155 16V7m-3 3h6m-26 39h46m-45 10h44" stroke="currentColor" stroke-width="2.1"/>
    <path d="M134 50h42m-35-2q1-15 12-25m-3 25 4-25m6 25-4-25m13 25q-1-15-12-25m-18 29v6m7 0v-6m6 6v-6m6 6v-6m6 6v-6m6 6v-6" stroke="white" fill="none" opacity=".68" stroke-width="1.5"/>
    <path d="M130 69l25-10 27 10v15h-52Z"/><path d="M131 69h50m-31 3v12m7 0V72m7 12V72m7 12V72" stroke="white" stroke-width="2" opacity=".78"/>
    <path d="M32 84V51q-22-1-15-8 2-5 10-5 6-7 14-1 12-1 13 8-2 5-19 6v33Z"/>
    <path d="M39 67Q79 37 141 57V84H39Z" opacity=".52"/>
    <path d="M41 84V51q26-19 59-18v7h8v6h8v6h8v6h8v5h10v21Z"/>
    <path d="M41 58q27-16 65-15M41 66q29-13 77-12M41 74q31-8 101-9" fill="none" stroke="white" stroke-width="1.4" opacity=".76"/>
    <g fill="white" opacity=".84">${[6, 7, 9, 10].map((n, i) =>
      Array.from({ length: n }, (_, j) => {
        const x = 46 + j * 9.9, y = 41.5 + i * 12.9 + (3 - i) * 4.15 * (1 - j / n) ** 2;
        return `<path d="M${x} ${y}v-3a2.7 2.7 0 0 1 5.4 0v3Z"/>`;
      }).join('')
    ).join('')}</g>`,
  lo: `<circle cx="72" cy="50" r="29" stroke="currentColor" stroke-width="2.5" fill="none"/>
    <g transform="translate(72 50)">${Array.from({ length: 16 }, (_, i) =>
      `<g transform="rotate(${i * 22.5})"><path d="M0 0V-29" stroke="currentColor" opacity=".66"/><ellipse cy="-30" rx="2.9" ry="2.2"/></g>`
    ).join('')}<circle r="4"/><path d="M-13 34 0-4 13 34H8L0 6l-8 28Z"/></g>
    <path d="M96 84V69h6v-7h9v-5h71v27Zm20-23V32h19v29zm-2-29 5-11h13l5 11zm6-13 5.5-14 5.5 14Z"/>
    <path d="M125.5 1v9m-7 10h15m-17 6v8m19-8v8M143 41v19m6-13v13m7-13v13m7-13v13m7-19v19m8-24v22m7-22v22" stroke="currentColor" stroke-width="1.6"/>
    <path d="M115 84V49h21v35zm58 0V42l5-5h7l4 5v42Z"/>
    <circle cx="125.5" cy="40" r="6.3" fill="white"/>
    <path d="M125.5 35v5l3.5 2" stroke="currentColor" fill="none" stroke-width="1.8"/>
    <path d="M115 50h21m-17 4v23m6.5-23v23m6.5-23v23m7-17h33m-33 8h33m-33 8h33m-30-13v19m6-19v19m6-19v19m6-19v19m6-19v19m11-33v25m6-25v25" stroke="white" stroke-width="1.35" opacity=".74"/>`,
  bc: `<path d="M44 84V65q4-8 8-3t14-5v27Zm111 0V52q4 10 11 8t14 4 13-6v26Z" opacity=".62"/>
    <path d="M108 4v12m-5-7h10" stroke="currentColor" stroke-width="2.9"/>
    <path d="M93 74q6-22 11-57l4-5 4 5q5 35 11 57Z"/>
    <path d="m108 22-5 24 5 8 5-8Z" fill="white" opacity=".69"/>
    ${[64, 82, 134, 152].map((x, i) =>
      `<g transform="translate(${x} ${i === 1 || i === 2 ? 12 : 23})">
        <path d="M-8 60Q-7 26-3 12l-1-6 4-6 4 6-1 6q4 14 5 48Z"/>
        <path d="M-4 13h8m-6 6h4m-5 5h6m-6 6h6m-7 6h8m-8 6h8m-9 6H5" stroke="white" opacity=".77" stroke-width="1.9"/>
      </g>`
    ).join('')}
    <path d="M55 84V68l11-10 6 6 12-15 5 9 8-16 11 15 10-15 9 16 5-9 12 15 6-6 11 10v16Z"/>
    <path d="M67 84q2-16 9-18 7 3 9 18m6 0q4-20 17-26 13 6 17 26m6 0q2-16 9-18 7 3 9 18" stroke="white" fill="none" opacity=".85" stroke-width="2"/>
    <path d="M101 84q0-12 7-15 7 3 7 15Z" fill="white" opacity=".72"/>`,
  am: `<path d="M30 84V49h6v-6h5v-6h8v6h5v6h5v35Zm32 0V36h-2v-4q9-1 9-6t7-5 7 5 9 6v4h-2v48Z"/>
    <path d="M93 84V43h-2v-3q11 0 11-13h11q0 13 11 13v3h-2v41Zm32 0V32h4v-5h4v-6h4v-6h7v6h4v6h4v5h4v52Z"/>
    <path d="M159 84V48h-2v-4h5l4-5h4v-5h8v5h4l4 5h5v4h-2v36Z"/>
    <g fill="white" opacity=".84">${[44, 76, 107, 140, 174].map((x, i) =>
      `<g transform="translate(${x} 0)"><path d="M-8 66v-7m8 7v-7m8 7v-7M-8 55v-7m8 7v-7m8 7v-7" stroke="white" stroke-width="3.6"/>
      ${i % 2 ? '<path d="M-8 44v-7m8 7v-7m8 7v-7M0 32v-6" stroke="white" stroke-width="3.6"/>' : '<circle cy="41" r="2.4"/>'}</g>`
    ).join('')}</g>
    <path d="M34 84q8-16 22 0h31q20-20 41 0h28q10-16 23 0Z" fill="white" opacity=".83"/>
    <path d="M20 75Q106 59 199 75" fill="none" stroke="white" stroke-width="2.4" opacity=".86"/>`,
  cp: `<path d="M144 84V52h4V41h11v11h4v32ZM146 38q10-10 7-26 9 13 8 26Z"/>
    <circle cx="154" cy="10" r="2.7"/><path d="M154 10V4m-2 2h4M145 40h17m-20 13h23" stroke="currentColor" stroke-width="1.9"/>
    <path d="M144 36q13 0 19-8m-13 1q9-2 10-6m-7-1 5-3m-11 35h14m-8-10v5" fill="none" stroke="white" stroke-width="1.85" opacity=".89"/>
    <path d="M34 84V51l13-13 13 13v33Zm28 0V40l14-17 14 17v44Zm30 0V49l12-14 13 14v35Zm27 0V47l12-13 11 13v37Zm46 0V50l12-16 12 16v34Z"/>
    <path d="M34 55h26m2-14h28m2 9h25m2-2h23m23 2h24" stroke="white" stroke-width="1.6" opacity=".79"/>
    ${[47, 76, 104, 131, 177].map((x, i) =>
      `<path transform="translate(${x} 0)" d="M-6 63v-6m6 6v-6m6 6v-6M-6 74v-6m6 6v-6m6 6v-6${i === 1 ? 'M-6 52v-6m6 6v-6m6 6v-6M0 37v-6' : ''}" stroke="white" stroke-width="2.65" opacity=".71"/>`
    ).join('')}
    <path d="M83 80q19-21 29-57v49Zm32-45q17 12 24 37h-24ZM76 77h72l-11 9H86Z" fill="white" opacity=".95"/>
    <path d="M113 79V19m1 3h11l-11 5" stroke="currentColor" stroke-width="1.6"/>`,
  zh: `<path d="M24 66 50 44l12 7 29-28 21 18 19-13 23 21 20-10 29 27v18H24Z" opacity=".26"/>
    <path d="m70 44 21-21 18 16-13-5-4 4-5-6Z" fill="white" opacity=".8"/>
    <path d="M29 84V65l11-9 12 9v19Zm20 0V62h6l8-11h16l15 16v17Z"/>
    <path d="M63 84V39h16v45Zm-2-46Q69 25 71 6q2 19 10 32Z"/>
    <path d="M71 2v10M59 39h24" stroke="currentColor" stroke-width="1.6"/>
    <circle cx="71" cy="48" r="5.4" fill="white"/>
    <path d="M71 44v4l3 2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M108 84V57l14-10h39l24 18v19Z"/>
    ${[123, 147].map((x) =>
      `<g transform="translate(${x} 0)">
      <path d="M-9 84V33h-1v-3h2q-1-8 8-15 9 7 8 15h2v3H9v51Z"/>
      <path d="M0 17V10m-3 2h6" stroke="currentColor" stroke-width="1.55"/>
      <path d="M-8 33H8M-4 37v10m8-10v10M-8 51H8M-4 56v6m8 0v-6" stroke="white" stroke-width="2.2" opacity=".79"/></g>`
    ).join('')}
    <path d="M89 84q9-16 25-16h61" fill="none" stroke="currentColor" stroke-width="4"/>
    <path d="M73 84q23-23 83-15" fill="none" stroke="white" stroke-width="2" opacity=".72"/>`,
  bk: `<path d="M63 84v-5h5v-6h4v-5h2l3-9h-2l4-6-1-2 3-5 3-17 2-13 2 13 3 17 3 5-1 2 4 6h-2l3 9h2v5h4v6h5v5Z"/>
    <path d="M86 9v15M52 39v30m68-30v30" stroke="currentColor" stroke-width="1.4"/>
    <path d="M41 84v-6l4-1v-7l3-6 4-18 4 18 3 6v7l4 1v6Zm68 0v-6l4-1v-7l3-6 4-18 4 18 3 6v7l4 1v6Z"/>
    <path d="M139 84V29h5v-5h13v19h-4v5h5v36Z"/>
    <path d="M139 40h5v6h6v5h7m-88 23h34m-28-7h22M80 57h12m-7 26V61h2v22" stroke="white" fill="none" opacity=".74" stroke-width="1.6"/>`,
  se: `<path d="M1 84q30-7 45-20 23-18 37-6l25 15 31 12Z"/>
    <path d="M61 57l1-28h6l1 28zm-4-31 1-6h14l1 6-4 5h-8zm7-6V4h2v16Z"/>
    <path d="M126 85q2-49 17-74h5q8 35 7 74Z"/>
    <path d="M146 12l-4 69M60 26h11" stroke="white" opacity=".72"/>
    <path d="M71 84V69h46v15Zm6-23h34v9H77Zm-8-4q18 0 25-10 6 9 25 10l-5 4H74Zm-6 10q21 1 31-9 9 10 31 9l-5 5H68Z"/>
    <path d="M72 73h44M75 60h38m-20 16v9m-12-9v9m24-9v9" stroke="white" opacity=".78" stroke-width="1.8"/>`,
  gz: `<path d="M44 85V35q8-6 15 0v50Zm23 0V26h5v-5h9v5h4v59Z"/>
    <path d="M107 85q14-39 5-60l18-6q-12 33 1 66Z"/>
    <path d="M120 23V4m2 17V10" stroke="currentColor" stroke-width="1.3"/>
    <path d="M113 27q10 15 14 55m-1-59q-4 31-14 59m2-48 11 10-10 12 13 15m-2-40-10 14 10 12-14 15" stroke="white" stroke-width=".95" opacity=".79" fill="none"/>
    <path d="M10 84h177m-85-1q40-31 75 1" fill="none" stroke="currentColor" stroke-width="2.4"/>`,
  sh: `<path d="M43 85l10-31h2l10 31h-3l-8-26-8 26z"/><path d="M52 74h4V27h-4z"/>
    <path d="M54 6V36m-1.2-12h2.4" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="54" cy="43" r="7.8"/><circle cx="54" cy="63" r="11.3"/><circle cx="54" cy="28" r="2.5"/>
    <path d="M45 61h18M47 66h14M48 42h12M49 45h10" stroke="white" stroke-opacity=".65"/>
    <path d="M83 85V53h3v-4h1v-5h3v-5h2v-5h2v-7h2v7h2v5h2v5h2v5h2v4h2v32Z"/>
    <path d="M95 28V19" stroke="currentColor"/>
    <path fill-rule="evenodd" d="M109 84l3-62h17l1 62Zm5-57 1 8h10l2-8Z"/>
    <path d="M135 85c-3-35 8-51 4-70l12-3c6 21 2 41 9 73Z"/>
    <path d="M111 84l10-47M149 14q4 19-5 33t-7 36M95 37V85M55 56v14" fill="none" stroke="white" stroke-width="1.5" stroke-opacity=".54"/>
    <path d="M169 85V57l7-5 7 5v28zm22 0V44l11-3v44zM25 85V69l7-4 7 4v16z"/> `,
  ty: `<path d="M-15 87 63 32q10 1 14 0l66 55Z" opacity=".42"/><path d="m42 47 21-15h14l21 19-18-5-6 3-8-6-10 5 5-6Z" fill="#fff" opacity=".9"/>
    <path fill-rule="evenodd" d="m104 86 14-31 5-41h2l5 41 14 31h-8l-6-14h-12l-6 14Zm13-20h14l-3-8h-8Zm4-14h6l-3-20Z"/>
    <path d="M115 54h18v5h-18zM119 32h10v4h-10zM123 6h2v14h-2zM71 86V51h10v35zM85 86V49h8v37zM157 86V46h12v40zM173 86V45h13v41z"/>
    <path d="M124 10v38m-7 15h14m-15 7h16" stroke="#fff" stroke-dasharray="3 2" opacity=".6"/>`,
  ky: `<path d="M104 3v21m-2-16h4m-4 3h4m-4 3h4m-4 3h4" stroke="currentColor" stroke-width="1.4"/>
    ${[0, 1, 2, 3, 4]
      .map(
        (i) => `<g transform="translate(104 ${16 + i * 13}) scale(${0.74 + i * 0.086} 1)">
      <path d="M-15 9h30v10h-30z" opacity=".78"/>
      <path d="M-30 7Q-14 6 0 0Q13 6 30 7L25 11H-25Z"/>
      <path d="M-25 11H25m-37 3h24" stroke="white" stroke-opacity=".58"/>
      <path d="M-10 13v4m6-4v4m8-4v4m6-4v4" stroke="currentColor" stroke-width="2"/></g>`
      )
      .join('')}
    <path d="M36 73q14-1 22-11h10q8 10 22 11H79V84H44V73zM138 69q13-2 20-11h12q9 10 20 11h-10v15h-34V69z"/>
    <path d="M43 73h38m64-4h37" stroke="white" opacity=".75"/>`,
  os: `<path d="M46 84 55 70h88l9 14z" opacity=".79"/>
    <g fill="currentColor">
      <path d="M77 19h43V35H77zM65 37h66v17H65zM56 54h84V70H56Z" opacity=".53"/>
      <path d="M67 21Q86 17 97 7Q108 17 129 21L123 24H73ZM55 37Q79 34 98 21Q119 34 142 37L136 41H61ZM44 54Q74 50 98 36Q124 50 151 54L143 58H51Z"/>
      <path d="M61 56 73 44l13 12Zm46 0 14-12 13 12ZM84 39l14-12 14 12Z" stroke="white" stroke-opacity=".7" stroke-width="1.15"/>
      <path d="M60 62h76M70 44h9m40 0h9M80 28h10m17 0h10" stroke="currentColor" stroke-width="3" stroke-dasharray="2 3"/>
      <path d="M54 70h90M50 79h97M75 24h46" stroke="white" opacity=".6" stroke-width="1.5"/>
    </g><path d="M163 84V33h8V84Zm-7-46h22V30h-22zm4-10h14v-4h-14zM166 10h2v16h-2z"/>`,
  sz: `<path d="M36 84V47l15-6v43Zm20 0V36h12v48Zm18 0 5-27 9-8v35Zm25 0 4-51 7-30 7 30 4 51Zm27 0 4-41h14l3 41Zm28 0q-2-52 13-59 9 19 6 59Zm23 0V41h12v43Z"/>
    <path d="M110 84V12M102 83l8-49 8 49m42 0q8-35 8-54" fill="none" stroke="white" opacity=".65"/>`,
  bj: `<path d="M73 57h58v18H73zM81 39h42v11H81Z M86 25h32v10H86Z" opacity=".53"/>
    <path d="M102 9v9" stroke="currentColor" stroke-width="2"/><circle cx="102" cy="9" r="2.4"/>
    <path d="M102 12Q113 23 128 25l-5 3H81l-5-3Q91 22 102 12Zm0 15q14 10 34 13l-6 4H74l-6-4q19-2 34-13Zm0 15q24 11 44 13l-8 4H66l-8-4q22-2 44-13Z"/>
    <path d="M71 60h62M78 45h49M82 29h40" stroke="white" opacity=".8" stroke-width="1.3"/>
    <path d="M79 61v13m8-13v13m9-13v13m12-13v13m9-13v13m8-13v13" stroke="currentColor" stroke-width="2.7"/>
    <path d="M64 74h76v4H64Zm-9 6h94v4H55Z"/>`,
  tw: `<path d="M108 85h-21l3-22h15zm-12-80h2v13h-2zM94 13h6v9h-6z"/>${[0, 1, 2, 3, 4, 5, 6, 7].map((i) => '<path d="M86 ' + (18 + 6 * i) + 'h22l-3 5H89Z"/>').join('')}
    <path d="M32 84V63h12v21Zm27 0V52h15v32Zm58 0V38l16 8v38Zm25 0V55h9v29Zm18 0V35h17v49Z"/>`,
  hk: `<path d="M25 85V60h10v25zm21 0V28q2-9 8-9t8 9v57zm22 0V46h12v39zm17 0V56l12-4v33Zm22 0V34l14-16 8 30v37zm32 0V42h15v43zm28 0V36h22v49Z"/>
    <path d="M112 31V10m9 11V5" stroke="currentColor"/><path d="m108 34 20 21-20 21m0-24 14-23m-13 22 19 23M50 23v58m7-58v58" stroke="white" opacity=".68" fill="none"/>`,
  sg: `<path d="M42 83 51 34h10l-2 49Zm25 0 9-49h10l-2 49Zm25 0 9-49h10l-2 49ZM34 29q49-8 93-3l-6 6-78 4Z"/>
    <circle cx="157" cy="54" r="23" stroke="currentColor" stroke-width="2.2" fill="none"/><path d="M146 85l11-31 12 31zm-11-31h43m-21-23v46m-15-39 30 32m0-32-30 32" fill="none" stroke="currentColor" stroke-width="1.1"/>`,
};
function skyline(key, id, mini = false) {
  const hills = ['ky', 'bj', 'tw', 'hk', 'se', 'bc', 'rm', 'zh'].includes(key);
  const tint = {
    sh: 211, ty: 227, ky: 164, os: 205, sz: 183, bj: 21, tw: 172, hk: 220, sg: 185,
    bk: 19, se: 237, gz: 188, pa: 229, rm: 15, lo: 257, bc: 348, am: 23, cp: 194, zh: 171,
  }[key] || 210;
  const buildings = (seed, y, width, amount) =>
    Array.from({ length: 43 }, (_, i) => {
      const num = (Math.sin((seed + i) * 9.742) * Math.cos((seed * 3 + i) * 5.21) + 1) / 2;
      const x = i * width - 68,
        h = 3 + Math.round(num * amount),
        w = width - 2 + Math.round(num * 6);
      return '<path d="M' + x + ' ' + y + 'v-' + h + 'h' + w + 'v' + h + 'Z"/>';
    }).join('');
  // Leave space for longer city names and the circular buttons above the spires.
  const inset = id === 'hero' && cities[key].city.length > 9;
  const art = inset ? 'translate(242 57) scale(.85 .9)'
    : ['pa', 'lo', 'bc', 'zh'].includes(key) ? 'translate(204 56) scale(1.04 .91)'
    : 'translate(204 48) scale(1.04 1)';
  const skyId = 'atSky' + id,
    fade = 'atFade' + id;
  return `<svg aria-hidden="true" viewBox="${mini ? '0 0 196 98' : '0 0 410 150'}" preserveAspectRatio="${mini ? 'xMidYMid meet' : 'none'}" style="color:hsl(${tint} 65% 53%)">
    <defs><linearGradient id="${skyId}" x2=".86" y2=".67"><stop stop-color="currentColor" stop-opacity=".025"/><stop offset="1" stop-color="currentColor" stop-opacity=".21"/></linearGradient>
    <linearGradient id="${fade}"><stop stop-color="#fff" stop-opacity="0"/><stop offset="${inset ? .625 : .51}" stop-color="#fff" stop-opacity="0"/><stop offset="${inset ? .75 : .675}" stop-color="#fff" stop-opacity=".76"/><stop offset=".93" stop-color="#fff"/></linearGradient>
    <mask id="m${id}"><rect x="0" y="0" width="410" height="150" fill="url(#${fade})"/></mask></defs>
    <rect x="-75" y="-18" width="490" height="170" fill="url(#${skyId})"/>
    <g ${mini ? '' : 'mask="url(#m' + id + ')"'}><g transform="${mini ? '' : art}" fill="currentColor">
      <circle cx="${hills ? 67 : 84}" cy="36" r="18" fill="#ffbf74" opacity=".85"/>
      <path d="M-24 56h50q7-9 15-3 9-12 22 0l45 3-9 1H5ZM105 23l21-3h29q5-7 13-5 6-4 17 4l18 4Z" fill="#fff" opacity=".65"/>
      ${hills ? '<path d="M-70 68Q28 24 66 55l46-19 26 11q22-20 139-14v55H-70Z" opacity=".18"/><path d="M-67 57Q38 68 101 56t115-9l44-5v42H-67Z" opacity=".13"/>' : ''}
      <g opacity=".22">${buildings(7, 85, 8, hills ? 13 : 40)}</g>
      <g opacity=".39">${buildings(1, 85, 8, hills ? 10 : 29)}</g>
      <g opacity=".92">${landmarks[key] || ''}</g>
      <g fill="hsl(${tint} 64% 39%)" opacity=".72">${buildings(2, 85, 9, 11)}</g>
      <path d="M-68 84h338v34H-68z" opacity=".22"/>
      <path d="M-76 85h350M65 89h22m13 4h27m-98-1h18m7 6h20m61-7h16m29 8h16" stroke="#fff" stroke-opacity=".72" stroke-width="1.6"/>
      <path d="M13 40q3.5-1 6 2 1.5-5 5-5M32 30q3.5-2 6 1 1.5-5 5-5" stroke="currentColor" opacity=".75" stroke-width="1.35" fill="none" stroke-linecap="round"/>
    </g></g></svg>`;
}
