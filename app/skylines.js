// Small original city sketches. Draw in one coordinate system so the skyline
// can also be used as a compact city-picker thumbnail.
const landmarks = {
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
  const hills = ['ky', 'bj', 'tw', 'hk', 'se'].includes(key);
  const tint = { sh: 211, ty: 227, ky: 164, os: 205, sz: 183, bj: 21, tw: 172, hk: 220, sg: 185, bk: 19, se: 237, gz: 188 }[key] || 210;
  const buildings = (seed, y, width, amount) =>
    Array.from({ length: 43 }, (_, i) => {
      const num = (Math.sin((seed + i) * 9.742) * Math.cos((seed * 3 + i) * 5.21) + 1) / 2;
      const x = i * width - 68,
        h = 3 + Math.round(num * amount),
        w = width - 2 + Math.round(num * 6);
      return '<path d="M' + x + ' ' + y + 'v-' + h + 'h' + w + 'v' + h + 'Z"/>';
    }).join('');
  const skyId = 'atSky' + id,
    fade = 'atFade' + id;
  return `<svg aria-hidden="true" viewBox="${mini ? '0 0 196 98' : '0 0 410 150'}" preserveAspectRatio="${mini ? 'xMidYMid meet' : 'none'}" style="color:hsl(${tint} 65% 53%)">
    <defs><linearGradient id="${skyId}" x2=".86" y2=".67"><stop stop-color="currentColor" stop-opacity=".025"/><stop offset="1" stop-color="currentColor" stop-opacity=".21"/></linearGradient>
    <linearGradient id="${fade}"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".51" stop-color="#fff" stop-opacity="0"/><stop offset=".675" stop-color="#fff" stop-opacity=".76"/><stop offset=".93" stop-color="#fff"/></linearGradient>
    <mask id="m${id}"><rect x="0" y="0" width="410" height="150" fill="url(#${fade})"/></mask></defs>
    <rect x="-75" y="-18" width="490" height="170" fill="url(#${skyId})"/>
    <g ${mini ? '' : 'mask="url(#m' + id + ')"'}><g transform="${mini ? '' : 'translate(204 48) scale(1.04 1)'}" fill="currentColor">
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
