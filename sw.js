// 고래웨어 휴대폰 알림: 앱을 닫아 둬도 알림을 띄운다
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{
  let d={};try{d=e.data?e.data.json():{}}catch(_){d={title:'고래웨어',body:e.data&&e.data.text()}}
  const base=self.registration.scope;
  e.waitUntil(self.registration.showNotification(d.title||'고래웨어',{body:d.body||'',icon:d.icon||base+'ds/brand/gw-192.png',badge:d.badge||base+'ds/brand/gw-face-96.png',tag:d.tag,renotify:true,data:{url:d.url||base+'gorae-ware.html'},lang:'ko'}));
});
self.addEventListener('notificationclick',e=>{
  e.notification.close();const url=(e.notification.data&&e.notification.data.url)||self.registration.scope+'gorae-ware.html';
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws){if(/gorae-ware(-next)?\.html/.test(w.url)&&'focus' in w){w.navigate(url);return w.focus()}}return self.clients.openWindow(url)}));
});
