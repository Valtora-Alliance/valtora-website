"""Knop en pop-up voor het gratis e-book (alleen Nederlandstalige pagina's)."""

WIDGET = """<div id="eb-fab" hidden><a href="/e-book/" aria-label="Download gratis ons e-book">Gratis e-book</a></div>
<div id="eb-pop" role="dialog" aria-modal="true" aria-labelledby="eb-pop-t" hidden>
<div class="eb-card">
<button type="button" class="eb-x" aria-label="Sluiten">&times;</button>
<img src="/img/ebook-cover.webp" alt="" width="140" height="198">
<div>
<p class="eb-k">Gratis e-book</p>
<p id="eb-pop-t" class="eb-t">Uw volgende stap ligt buiten Europa.</p>
<p class="eb-s">Tien redenen om uw vermogen te spreiden, met cijfers, grafieken en een zelftest.</p>
<a class="eb-b" href="/e-book/">Download het e-book</a>
<button type="button" class="eb-n">Nee, bedankt</button>
</div>
</div>
</div>
<style>
#eb-fab{position:fixed;right:20px;bottom:20px;z-index:60}
#eb-fab a{display:inline-flex;align-items:center;gap:8px;background:#C9A227;color:#0B2545;font:600 16px 'Source Sans 3','Segoe UI',sans-serif;text-decoration:none;padding:14px 22px;border-radius:999px;box-shadow:0 8px 24px rgba(11,37,69,.25)}
#eb-fab a::before{content:"";width:14px;height:16px;background:#0B2545;-webkit-mask:linear-gradient(#000 0 0) top/100% 70% no-repeat,linear-gradient(#000 0 0) bottom/100% 15% no-repeat;mask:linear-gradient(#000 0 0) top/100% 70% no-repeat,linear-gradient(#000 0 0) bottom/100% 15% no-repeat}
#eb-fab a:hover{background:#B8921E}
#eb-pop{position:fixed;inset:0;z-index:70;background:rgba(11,37,69,.55);display:flex;align-items:center;justify-content:center;padding:20px}
#eb-pop[hidden],#eb-fab[hidden]{display:none}
#eb-pop .eb-card{position:relative;background:#fff;border-top:4px solid #C9A227;border-radius:6px;max-width:560px;width:100%;padding:32px;display:flex;gap:24px;align-items:flex-start;font-family:'Source Sans 3','Segoe UI',sans-serif;color:#0B2545;box-shadow:0 20px 48px rgba(11,37,69,.35)}
#eb-pop img{width:140px;height:auto;flex:none;box-shadow:0 8px 20px rgba(11,37,69,.25)}
#eb-pop .eb-k{margin:0 0 6px;font-size:13px;letter-spacing:.16em;text-transform:uppercase;font-weight:600;color:#9A7A14}
#eb-pop .eb-t{margin:0 0 10px;font-family:'EB Garamond',Georgia,serif;font-size:28px;line-height:1.15}
#eb-pop .eb-s{margin:0 0 20px;color:#4A5C70;font-size:16px;line-height:1.5}
#eb-pop .eb-b{display:inline-block;background:#C9A227;color:#0B2545;font-weight:600;text-decoration:none;padding:13px 22px;border-radius:4px}
#eb-pop .eb-n{display:block;margin-top:12px;background:none;border:0;padding:4px 0;font:inherit;font-size:14px;color:#5B7290;text-decoration:underline;cursor:pointer}
#eb-pop .eb-x{position:absolute;top:8px;right:10px;width:40px;height:40px;background:none;border:0;font-size:28px;line-height:1;color:#5B7290;cursor:pointer}
@media (max-width:560px){#eb-pop img{display:none}#eb-pop .eb-card{padding:28px 24px}#eb-fab{right:14px;bottom:14px}}
</style>
<script>
(function(){
  if (location.pathname.indexOf('/e-book') === 0) return;
  var fab = document.getElementById('eb-fab'), pop = document.getElementById('eb-pop');
  var KEY = 'vt-ebook-pop', last = null, shown = false;
  function store(v){ try { localStorage.setItem(KEY, v); } catch (e) {} }
  function seenRecently(){ try { var t = +localStorage.getItem(KEY); return t && (Date.now() - t) < 30*864e5; } catch (e) { return true; } }
  function onScroll(){
    var y = window.scrollY || 0, h = document.documentElement.scrollHeight - window.innerHeight;
    fab.hidden = y < 500;
    if (!shown && h > 0 && y / h > 0.5) open();
  }
  function open(){
    if (shown || seenRecently()) { shown = true; return; }
    shown = true; store(Date.now()); last = document.activeElement;
    pop.hidden = false; pop.querySelector('.eb-b').focus();
  }
  function close(){ pop.hidden = true; if (last && last.focus) last.focus(); }
  pop.querySelector('.eb-x').addEventListener('click', close);
  pop.querySelector('.eb-n').addEventListener('click', close);
  pop.addEventListener('click', function(e){ if (e.target === pop) close(); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !pop.hidden) close(); });
  window.addEventListener('scroll', onScroll, { passive: true });
  setTimeout(open, 30000);
  onScroll();
})();
</script>
"""
