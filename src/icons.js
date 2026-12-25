const paths={
  water:'M12 2c-1.7 3.7-7.2 7.9-7.2 12.1a7.2 7.2 0 0 0 14.4 0C19.2 9.9 13.7 5.7 12 2ZM8 14c0 2.3 1.6 4 4.2 4',
  zoom:'M19.5 19.5 16 16M17.6 10.5a7.1 7.1 0 1 1-14.2 0 7.1 7.1 0 0 1 14.2 0ZM7.3 10.5h6.4M10.5 7.3v6.4',
  down:'m5.5 8.5 6.5 6.4 6.5-6.4',
  walk:'M13.5 5.3a1.7 1.7 0 1 1 .02-3.4 1.7 1.7 0 0 1-.02 3.4ZM5 12l1.8-4 5.1-1.1 3.3 3.2 4.2.9M11.9 7l-1.7 6.4 4.8 2.9 1.3 5.2M9.7 14l-1.2 3.5-4.1 3',
  book:'M12 6.1C8.2 3.9 6.1 4 2.7 4.9v14c3.5-.9 5.7-.9 9.3 1 3.6-1.9 5.8-1.9 9.3-1v-14C18 4 15.6 4 12 6.1Zm0 0v13.8M5.7 8.3l3.6.6m-3.6 3 3.6.6m5.4-3.6 3.6-.6m-3.6 4.2 3.6-.6',
  mute:'M3 9h4l5-4v14l-5-4H3ZM16 9.5l5 5m0-5-5 5',
  sound:'M3 9h4l5-4v14l-5-4H3ZM15.7 8.8a4.4 4.4 0 0 1 0 6.4M18.6 5.8a8.6 8.6 0 0 1 0 12.4',
  full:'M3 9V4h5m8 0h5v5M3 15v5h5m8 0h5v-5',
  small:'M8 4v5H3m13-5v5h5M8 20v-5H3m13 5v-5h5',
  hide:'M2 12S5.6 5.5 12 5.5 22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Zm6.7 0a3.3 3.3 0 1 0 6.6 0 3.3 3.3 0 1 0-6.6 0M4 3l16 18',
  show:'M2 12S5.6 5.5 12 5.5 22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Zm6.7 0a3.3 3.3 0 1 0 6.6 0 3.3 3.3 0 1 0-6.6 0',
  pause:'M8.5 5.8v12.4m7-12.4v12.4',
  play:'M7.7 4.8v14.4L18.9 12Z',
  relight:'M12 2c.1 6.1-5.4 7-5.9 11.1-.8-1.1-1.2-2.3-1.1-3.7C.8 17 7.7 22 12 22c6.6 0 10.8-6.8 6.4-13.7.1 2-1.2 3.8-2.2 4.5.8-4.2-.8-8.1-4.2-10.8Zm0 11c-.3 3.1-4.8 4.7-1 8.8m2.8-.3q2.4-3.3-1.8-8.5',
  auto:'M12 6.1C6.8 6.1 2 8.4 2 12c0 3.4 4.8 5.8 10 5.8s10-2.4 10-5.8c0-1.3-.8-2.5-2.2-3.6M10 3l3.7 3L10 9m.1 3a1.9 1.9 0 1 0 3.8 0 1.9 1.9 0 1 0-3.8 0',
  reset:'M4 11a8 8 0 1 1 1.8 6.1M4 5v6h6M12 9v3l2.3 1.5',
  back:'M21 12H3l7-7M3 12l7 7',
  next:'M3 12h18l-7-7m7 7-7 7',
  link:'M6 18 18 6M8 6h10v10',
  close:'M5 5l14 14M19 5 5 19',
  camera:'M3 7h4l1.6-2.7h6.8L17 7h4v13H3Zm5 6.4a4 4 0 1 0 8 0 4 4 0 1 0-8 0M18 9.5h.35',
  settings:'M3.4 6.1H7m4 0h9.6M3.4 12h9.4m4 0h3.8M3.4 17.9H7m4 0h9.6M7 6.1a2 2 0 1 0 4 0 2 2 0 1 0-4 0m5.8 5.9a2 2 0 1 0 4 0 2 2 0 1 0-4 0M7 17.9a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
}
export function icon(key){
 return `<svg aria-hidden="true" focusable="false" width="22" height="22" viewBox="0 0 24 24" fill="${key==='play'?'currentColor':'none'}" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="${key==='pause'?2.55:1.52}"><path d="${paths[key]}"/></svg>`
}
export const crest=`<svg class="crest" width="39" height="46" viewBox="0 0 44 53" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path stroke-width="1.35" d="M22 2v6M12 9h20l-3 3q10 2 12 13c-1 7-4 10-12 13l3 3H12l3-3C7 35 4 32 3 25Q5 14 15 12Z"/>
  <path d="M14 12h16M14 38h16M11 10H6l2-2m25 2h5l-2-2M14 42h16m-8 0v9m-3-7v4m6-4v4M20 12q-22 13 0 26m4-26q22 13 0 26M8 18h28M8 32h28M3 25h12m14 0h12"/>
  <path d="m22 14 2.1 7.6L30 25l-5.9 3.4L22 36l-2.1-7.6L14 25l5.9-3.4Z" fill="currentColor" stroke-width=".65"/>
</svg>`
