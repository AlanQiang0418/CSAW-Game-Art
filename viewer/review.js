const { part, revision, change, detail } = document.body.dataset
const stage = document.querySelector('#stage')
const slider = document.querySelector('input')
const mode = document.querySelector('#mode')
const shots = document.querySelectorAll('[data-shot]')
const subjects = document.querySelectorAll('[data-subject]')
const error = document.querySelector('#error')
const images = document.querySelectorAll('figure img')
const links = document.querySelectorAll('.links a')
const captions = document.querySelectorAll('figcaption')
const narrow = matchMedia('(max-width: 720px) and (orientation: portrait)')
let manualLayout = false

function split() {
  stage.style.setProperty('--split', slider.value + '%')
  slider.setAttribute('aria-valuetext', captions[0].textContent + ' ' + slider.value + '%')
}
function show(button) {
  const shot = button.dataset.shot
  const glb = shot === 'glb'
  const selected = document.querySelector('[data-subject][aria-pressed=true]')
  const closeup = selected ? selected.dataset.subject : detail
  const view = selected ? closeup + (shot === 'front' ? '' : '-' + shot) : shot
  shots.forEach(b => b.setAttribute('aria-pressed', String(b === button)))
  stage.classList.toggle('macro', shot === 'grain')
  stage.classList.toggle('tall', Boolean(selected?.hasAttribute('data-tall')))
  const frame = shot === 'pose' ? '第 ' + selected.dataset.frame + ' 帧' : ''
  error.hidden = true
  images.forEach((image, i) => {
    const version = Number(revision) - 1 + i
    const label = glb ? 'V' + revision + (i ? '　轻量版' : '　完整版') : version + ' 版'
    const file = glb ? revision + (i ? '-lite-' : '-full-') + closeup : version + '-' + view
    const finish = i ? (selected?.dataset.finish || change) : '基准'
    captions[i].textContent = glb ? label : label + '　' + (frame || finish)
    links[i].textContent = glb ? (i ? '轻量版原图' : '完整版原图') : label + '原图'
    image.alt = [label, selected ? selected.textContent : part, frame || button.textContent].join(' ')
    image.onerror = () => { error.hidden = false }
    image.src = links[i].href = '../images/' + file + '.webp'
  })
  split()
}
function layout(paired) {
  stage.classList.toggle('pair', paired)
  mode.textContent = paired ? '滑动对照' : '并排查看'
  document.querySelector('#hint').textContent = paired
    ? '点击原图查看完整分辨率。' : '左右拖动画面，或选中分隔线后按方向键。'
}
function fitOrientation() {
  if (!manualLayout) {
    layout(document.body.classList.contains('wide') && narrow.matches && !stage.classList.contains('tall'))
  }
}
shots.forEach(button => button.onclick = () => show(button))
subjects.forEach(button => button.onclick = () => {
  subjects.forEach(b => b.setAttribute('aria-pressed', String(b === button)))
  show(document.querySelector('[data-shot][aria-pressed=true]'))
  if (document.body.classList.contains('stock')) fitOrientation()
})
slider.oninput = split
mode.onclick = () => {
  manualLayout = true
  layout(!stage.classList.contains('pair'))
}
show(shots[0])
if (stage.classList.contains('pair')) layout(true)
else fitOrientation()
if (document.body.matches('.stock, .optic, .front')) narrow.addEventListener('change', fitOrientation)
