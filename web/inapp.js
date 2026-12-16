/* 라오 패스 앱 안에서 열린 학습 화면: 저장할 때마다 앱에 알려 바로 동기화해요. */
(function(){
var inApp=false;
try{inApp=window.parent!==window&&!!window.parent.LaoApp}catch(e){inApp=false}
if(inApp){
  try{
    var orig=Storage.prototype.setItem;
    localStorage.setItem=function(k,v){orig.call(localStorage,k,v);try{window.parent.LaoApp.changed(k)}catch(e){}};
  }catch(e){}
  document.documentElement.classList.add('in-app');
  return;
}
/* 앱 밖에서 이 파일을 바로 열었을 때: 앱 홈으로 가는 링크 */
var a=document.createElement('a');
a.href='index.html';a.textContent='← 라오 패스 앱 홈';
a.style.cssText='position:fixed;left:12px;bottom:12px;z-index:50;background:#0b3b2a;color:#fff;padding:10px 14px;border-radius:999px;font:600 14px system-ui,sans-serif;text-decoration:none';
document.body.appendChild(a);
})();
