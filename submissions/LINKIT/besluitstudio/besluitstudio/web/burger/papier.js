/* Paper letter: spread the content over A4 pages (210 × 297 mm). Shared by Mijn besluit and the /brief page.
   Runs again after a resize: it first joins the pages back into one, then splits them anew. */
'use strict';

const LIJST = /^(UL|OL)$/;
const KOP = /^H[1-6]$/;
// Sheet widths to try (CSS px; 794 = A4 at 96 dpi). A wider sheet keeps the A4 ratio and the font size,
// so more text fits; the first width that puts the QR code on page 1 wins.
const MATEN = [794, 840, 890, 940, 990, 1040, 1090, 1140, 1190, 1240];

function nieuwePagina(na) {
  const pagina = document.createElement('div');
  pagina.className = 'pagina volgende';
  const inhoud = document.createElement('div');
  inhoud.className = 'pagina-inhoud';
  pagina.append(inhoud);
  na.after(pagina);
  return pagina;
}

function samenvoegen(papier) {
  const [eerste, ...rest] = papier.querySelectorAll('.pagina');
  const doel = eerste.querySelector('.pagina-inhoud');
  for (const pagina of rest) {
    for (const el of [...pagina.querySelector('.pagina-inhoud').children]) {
      const vorige = doel.lastElementChild;
      // A list that was split over two pages becomes one list again.
      if (el.dataset.vervolg && vorige && vorige.tagName === el.tagName) vorige.append(...el.children);
      else doel.append(el);
    }
    pagina.remove();
  }
  return eerste;
}

function verdeel(papier) {
  let pagina = samenvoegen(papier);
  const vol = el => el.scrollHeight > el.clientHeight + 1;
  for (let n = 0; n < 20; n++) {
    const inhoud = pagina.querySelector('.pagina-inhoud');
    if (!vol(inhoud)) break;
    const volgende = nieuwePagina(pagina);
    const daar = volgende.querySelector('.pagina-inhoud');
    for (;;) {
      if (!vol(inhoud)) break;
      const laatste = inhoud.lastElementChild;
      if (LIJST.test(laatste.tagName) && laatste.children.length > 1) {
        // Split long lists item by item.
        let vervolg = daar.firstElementChild;
        if (!(vervolg && vervolg.dataset.vervolg && vervolg.tagName === laatste.tagName)) {
          vervolg = document.createElement(laatste.tagName);
          vervolg.dataset.vervolg = '1';
          daar.prepend(vervolg);
        }
        vervolg.prepend(laatste.lastElementChild);
      } else if (inhoud.children.length > 1) {
        // A list moving whole takes back the items that went ahead of it.
        const vervolg = daar.firstElementChild;
        if (vervolg && vervolg.dataset.vervolg && vervolg.tagName === laatste.tagName) { laatste.append(...vervolg.children); vervolg.remove(); }
        daar.prepend(laatste);
      }
      else break;  // one block taller than a page: leave it
    }
    // Keep a heading together with the text below it.
    while (inhoud.children.length > 1 && KOP.test(inhoud.lastElementChild.tagName)) daar.prepend(inhoud.lastElementChild);
    if (!daar.children.length) { volgende.remove(); break; }
    pagina = volgende;
  }
}

function nummer(papier) {
  const alle = [...papier.querySelectorAll('.pagina')];
  const tekst = papier.dataset.paginatekst || '{n} / {totaal}';
  alle.forEach((p, i) => {
    let nr = p.querySelector('.paginanummer');
    if (!nr) { nr = document.createElement('p'); nr.className = 'paginanummer'; p.append(nr); }
    nr.textContent = alle.length > 1 ? tekst.replace('{n}', i + 1).replace('{totaal}', alle.length) : '';
  });
}

function pagineer(papier) {
  if (!papier || !papier.querySelector('.pagina')) return;
  papier.style.zoom = '';
  // On a small screen the letter is one flowing sheet, not A4.
  if (getComputedStyle(papier.querySelector('.pagina')).aspectRatio === 'auto') {
    papier.style.removeProperty('--pagina-breedte');
    papier.style.removeProperty('--schaal');
    verdeel(papier);
    return nummer(papier);
  }
  for (const breedte of MATEN) {
    papier.style.setProperty('--pagina-breedte', breedte + 'px');
    papier.style.setProperty('--schaal', (breedte / MATEN[0]).toFixed(4));
    verdeel(papier);
    const qr = papier.querySelector('.qr-blok');
    if (!qr || papier.querySelector('.pagina').contains(qr)) break;
  }
  nummer(papier);
  // Scale the whole sheet down when it is wider than the room it has, like a PDF viewer does.
  const ouder = papier.parentElement, st = getComputedStyle(ouder);
  const ruimte = ouder.clientWidth - parseFloat(st.paddingLeft) - parseFloat(st.paddingRight);
  if (ruimte < papier.offsetWidth) papier.style.zoom = (ruimte / papier.offsetWidth).toFixed(4);
}
