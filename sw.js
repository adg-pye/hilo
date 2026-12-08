/* Hilo: lectura sin conexión.
   Las páginas y la lista de números se piden primero a la red (así siempre ves lo último)
   y, si no hay conexión, se sirven desde la copia guardada en el móvil. */
var CACHE = "hilo-v1";
var CORE = ["./", "index.html", "numeros.json", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"];

function guardar(paths){
  return caches.open(CACHE).then(function(c){
    return Promise.all(paths.map(function(p){
      return c.match(p).then(function(hit){ return hit || c.add(p).catch(function(){}); });
    }));
  });
}
function todosLosNumeros(){
  return fetch("numeros.json", {cache: "no-cache"}).then(function(r){ return r.json(); })
    .then(function(j){ return (j.numeros || []).map(function(x){ return x.path; }).filter(Boolean); })
    .catch(function(){ return []; });
}

self.addEventListener("install", function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){ return c.addAll(CORE); })
    .then(todosLosNumeros).then(guardar).then(function(){ return self.skipWaiting(); }));
});
self.addEventListener("activate", function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){ return k !== CACHE; }).map(function(k){ return caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});
self.addEventListener("message", function(e){
  if(e.data && e.data.tipo === "guardar" && Array.isArray(e.data.paths)) e.waitUntil(guardar(e.data.paths));
});
self.addEventListener("fetch", function(e){
  var req = e.request;
  if(req.method !== "GET") return;
  var url = new URL(req.url);
  if(url.origin === location.origin){
    e.respondWith(fetch(req).then(function(res){
      if(res && res.ok){ var copy = res.clone(); caches.open(CACHE).then(function(c){ c.put(req, copy); }); }
      return res;
    }).catch(function(){
      return caches.match(req, {ignoreSearch: true}).then(function(hit){
        return hit || (req.mode === "navigate" ? caches.match("index.html") : Response.error());
      });
    }));
  } else if(/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)){
    e.respondWith(caches.match(req).then(function(hit){
      return hit || fetch(req).then(function(res){ var copy = res.clone(); caches.open(CACHE).then(function(c){ c.put(req, copy); }); return res; });
    }));
  }
});
