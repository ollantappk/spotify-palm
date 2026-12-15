(function () {
  "use strict";
  var power = document.getElementById("power"), play = document.getElementById("play");
  var volume = document.getElementById("volume"), camera = document.getElementById("camera");
  var status = document.getElementById("status"), active = false, pending = false;
  var client, ready = false, stoppingAt = 0, dragging = false;
  function fail(message) {
    ready = false; active = false; pending = false;
    power.disabled = false; power.textContent = "Reintentar auxiliar";
    play.disabled = volume.disabled = true; camera.disabled = false;
    document.getElementById("cameraStatus").textContent = "● Cámara apagada · auxiliar detenido";
    document.getElementById("progress").value = 0;
    status.textContent = message;
  }
  function receive(obj) {
    if (obj.event === "fatal") { if (client) client.stop(); fail(obj.message); return; }
    if (obj.event === "ready") { ready = true; pending = false; }
    if (obj.event === "warning") status.textContent = obj.message;
    if (obj.event === "state") {
      active = !!obj.active; pending = !!obj.busy;
      if (!active && !pending) stoppingAt = 0;
      status.textContent = obj.status;
      document.getElementById("cameraStatus").textContent = active ? "● Cámara activa · local" : "● Cámara apagada";
      document.getElementById("hint").textContent = obj.hint || "Una mano, frente a la cámara.";
      document.getElementById("progress").value = obj.progress || 0;
      if (obj.volume !== null && obj.volume !== undefined && !dragging) {
        volume.value = obj.volume;
        document.getElementById("volumeValue").textContent = obj.volume + "%";
      }
    }
    power.disabled = !ready;
    power.textContent = (active || pending) ? "Desactivar" : "Activar gestos";
    play.disabled = volume.disabled = !ready || pending;
    camera.disabled = active || pending;
  }
  function boot() {
    power.disabled = true; status.textContent = "Iniciando auxiliar local…";
    try {
      if (typeof cep_node === "undefined") throw new Error("Abre este panel desde After Effects 25/26 en Windows.");
      var req = cep_node.require;
      if (cep_node.process.platform !== "win32") throw new Error("Esta versión requiere Windows x64.");
      var dir = decodeURIComponent(window.location.pathname.substring(1));
      var path = req("path");
      var exe = path.join(path.dirname(dir), "bin", "SpotifyPalmHelper", "SpotifyPalmHelper.exe");
      client = new window.SpotifyPalmClient(req("child_process").spawn, exe, receive);
      client.start();
    } catch (e) { fail(e.message); }
  }
  power.addEventListener("click", function () {
    if (!ready) { boot(); return; }
    if (active || pending) {
      stoppingAt = Date.now(); client.send({cmd:"stop"});
      status.textContent = "Desactivando cámara…";
    } else {
      pending = true; power.textContent = "Desactivar";
      client.send({cmd:"start",camera:Number(camera.value)});
    }
  });
  play.addEventListener("click", function () { client.send({cmd:"toggle"}); });
  volume.addEventListener("input", function () {
    dragging = true; document.getElementById("volumeValue").textContent = volume.value + "% (solicitud)";
  });
  volume.addEventListener("change", function () {
    client.send({cmd:"volume",value:Number(volume.value)}); dragging = false;
  });
  setInterval(function () {
    if (client) client.tick();
    if (stoppingAt && Date.now() - stoppingAt > 4000) {
      stoppingAt = 0; client.stop(); fail("Se detuvo el auxiliar para liberar la cámara. Pulsa Reintentar.");
    }
  }, 1000);
  window.addEventListener("beforeunload", function () { if (client) client.stop(); });
  document.addEventListener("visibilitychange", function () {
    if (document.hidden && client) {
      client.stop(); fail("Panel oculto: auxiliar detenido. Pulsa Reintentar al volver.");
    }
  });
  boot();
}());
