/* Christmas and New Year's Eve pages: the row of photos slides sideways as the visitor scrolls the page.
   Nothing moves by itself. Visitors who ask their device for less motion get a row they can swipe instead. */
(function(){
  var reels=[].slice.call(document.querySelectorAll('.fx-reel'));
  if(!reels.length)return;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  var waiting=false;
  function place(){
    waiting=false;
    var vh=window.innerHeight,vw=document.documentElement.clientWidth;
    reels.forEach(function(r){
      var t=r.firstElementChild,b=r.getBoundingClientRect();
      if(b.bottom<-80||b.top>vh+80)return;
      var span=t.offsetWidth-vw;
      if(span<=0){t.style.transform='';return}
      var p=(vh-b.top)/(vh+b.height);p=Math.max(0,Math.min(1,p));
      t.style.transform='translate3d('+(-p*span).toFixed(1)+'px,0,0)';
    });
  }
  function ask(){if(!waiting){waiting=true;requestAnimationFrame(place)}}
  reels.forEach(function(r){r.classList.add('is-live')});
  window.addEventListener('scroll',ask,{passive:true});
  window.addEventListener('resize',ask);
  place();
})();
