/* Short films on the Christmas, New Year's Eve and catering pages.
   They are silent, play only while on screen, and each has a pause button.
   Visitors who ask their device for less motion get a still image and a play button instead. */
(function(){
  var vids=[].slice.call(document.querySelectorAll('video.autov'));if(!vids.length)return;
  var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  vids.forEach(function(v){
    var b=v.parentNode.querySelector('.vbtn'),stopped=still;
    function show(){var p=v.paused;if(b){b.classList.toggle('is-paused',p);b.setAttribute('aria-label',p?'Play video':'Pause video')}}
    function play(){var r=v.play();if(r&&r.catch)r.catch(function(){})}
    v.muted=true;
    v.addEventListener('play',show);v.addEventListener('pause',show);
    if(b)b.addEventListener('click',function(){if(v.paused){stopped=false;play()}else{stopped=true;v.pause()}});
    if('IntersectionObserver' in window){
      new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){if(!stopped)play()}else v.pause()})},{threshold:.35}).observe(v);
    }else if(!stopped)play();
    show();
  });
})();
