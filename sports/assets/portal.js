document.getElementById('sports-quiz')?.addEventListener('submit',function(e){e.preventDefault();const answer=new FormData(this).get('answer');document.getElementById('quiz-result').textContent=answer==='a'?'正解！ 三種目の違いを知ると観戦がさらに面白くなります。':'もう一度挑戦してみましょう。答えと解説も開けます。';});

const menu = document.querySelector('.site-menu');
if (menu) {
  const trigger = menu.querySelector('summary');
  menu.addEventListener('click', event => {
    if (event.target.closest('a')) menu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) { menu.open = false; trigger.focus(); }
  });
  document.addEventListener('click', event => {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
}
