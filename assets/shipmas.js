// Taipei time. Derive the slide from wall time, even after an offline restart.
const shipmasStart = Date.parse('2026-12-25T13:00:00+08:00');
const shipmasEnd = Date.parse('2026-12-25T17:00:00+08:00');
const ship = document.getElementById('ship');
const art = SHIP_ART;
const door=document.body.dataset.role==='door'
const slides=door?[
['台中聖誕聚會','Codex Shipmas','Taichung','歡迎來到 Monospace',0],
['台中聖誕聚會','Codex Shipmas','Taichung','用 AI 做一份聖誕禮物',1]
]:[
['Codex Shipmas Taichung','準備好筆電','一起動手做禮物','第一次用 Codex 也歡迎',2],
['Codex Shipmas Taichung','這份聖誕禮物','想送給誰？','試試數位賀卡、一段訊息或小遊戲',0],
['Codex Shipmas Taichung','分享你的作品','說說背後的故事','你想讓對方打開禮物時，看到什麼？',1]]

let previousSlide = -1;
function updateShipmas(now) {
  const slide = now >= shipmasStart && now < shipmasEnd
    ? Math.floor((now - shipmasStart) / (door ? 10000 : 12000)) % slides.length
    : -1;
  if (slide === previousSlide) return;
  previousSlide = slide;
  document.body.classList.toggle('shipmas', slide >= 0);
  if (slide < 0) {
    ship.textContent = '';
    return;
  }
  const [label, a, b, c, pic] = slides[slide];
  ship.innerHTML = '<div class="words"><div class="tag"><b>12.25</b>' + label +
    '</div><div class="big">' + a + '<br>' + b +
    '</div><div class="line">' + c + '</div></div>' + art[pic];
}
