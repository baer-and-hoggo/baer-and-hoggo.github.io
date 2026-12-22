// Every copy button carries the plain text an editor would paste.
document.querySelectorAll('[data-copy-text]').forEach(button=>button.addEventListener('click',async()=>{
  const label=button.textContent;
  try{await navigator.clipboard.writeText(button.dataset.copyText);button.textContent='Copied';button.classList.add('copied')}
  catch{button.textContent='Select the text';}
  setTimeout(()=>{button.textContent=label;button.classList.remove('copied')},1600);
}));
